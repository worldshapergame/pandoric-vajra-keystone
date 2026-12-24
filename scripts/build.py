"""Assembles the Vajra Keystone: every moving part is its own object on a real pivot."""
import bpy, math
import numpy as np
from mathutils import Matrix, Euler
import meshkit as K
from meshkit import Buf, layers, empty, link, mat4, Rx, Ry, Rz
from faces import *
from floorart import floor_art, base_art
import materials

D = math.radians
GYRO = dict(r2=(.475, .530), r1=(.408, .460), a=.225, wall=.055, stone=.145)
TIERS, STEP, TOP0 = 7, .187, -.565
RISE = STEP * (TIERS - 1)
HINGE_Y, HINGE_Z, SURF = -1.0, -.81, .955
PRONG_R, PRONG_Z, PRONG_L = 1.384, .93, (.62, .62, .64)
FEET = 1.03

def ann(b, r0, r1, z0, z1, c, mat, M=None, n=160):
    b.lathe([(r0, z0 + c), (r0 + c, z0), (r1 - c, z0), (r1, z0 + c), (r1, z1 - c), (r1 - c, z1), (r0 + c, z1), (r0, z1 - c)], n, mat, M, closed=True)

def cyl(b, r, z0, z1, c, mat, M=None, n=32):
    b.lathe([(1e-4, z0), (r - c, z0), (r, z0 + c), (r, z1 - c), (r - c, z1), (1e-4, z1)], n, mat, M)

def ball(b, r, mat, M=None, n=24):
    t = np.linspace(-PI / 2 + .02, PI / 2 - .02, n // 2)
    b.lathe(np.c_[r * np.cos(t), r * np.sin(t)], n, mat, M)

def sun_face(b, R=.206, h=.098):
    """sculpted face: half-closed eyes belong equally to the sunstone and to a Buddha"""
    nr, na = 120, 260
    r = np.linspace(0, 1, nr)[:, None]; a = np.linspace(0, 2 * PI, na)[None]
    u, v = r * np.cos(a), r * np.sin(a)
    G = lambda x, y, sx, sy, A: A * np.exp(-((u - x) / sx) ** 2 - ((v - y) / sy) ** 2)
    z = .62 * np.sqrt(np.clip(1 - (r * .985) ** 2, 0, 1)) * np.ones_like(a)
    for s in (1, -1):
        su = s * u
        brow = .17 + .13 * np.sin(np.clip((su - .06) / .62, 0, 1) * PI) ** .8 + .12
        z += .15 * np.exp(-((v - brow) / .050) ** 2) * np.exp(-((su - .32) / .27) ** 4)
        z += G(s * .31, .12, .22, .12, -.34) + G(s * .31, .075, .165, .085, .34)
        lid = .055 - .055 * np.cos(np.clip((su - .31) / .19, -1, 1) * PI / 2)
        z -= .13 * np.exp(-((v - lid) / .017) ** 2) * np.exp(-((su - .31) / .19) ** 6)
        z -= .05 * np.exp(-((v - lid - .115) / .014) ** 2) * np.exp(-((su - .31) / .18) ** 6)
        z += G(s * .44, -.20, .24, .22, .12) + G(s * .078, -.175, .055, .050, .15) + G(s * .075, -.375, .075, .035, .12)
        z -= G(s * .235, -.42, .05, .05, .07) + G(s * .25, -.24, .05, .16, .05)
    z += .30 * np.exp(-(u / (.050 + .035 * np.clip(.2 - v, 0, 1))) ** 2) * (1 / (1 + np.exp(-(v + .20) / .022))) * (1 / (1 + np.exp((v - .22) / .06)))
    z += G(0, -.475, .13, .045, .15) + G(0, -.72, .17, .12, .15) - G(0, -.565, .15, .04, .07) - G(0, -.29, .022, .05, .05) + G(0, .46, .045, .045, .12)
    z -= .12 * np.exp(-((v + .418 + .10 * u * u * -4) / .014) ** 2) * np.exp(-(u / .20) ** 6)
    P = np.stack([u * R, v * R, .004 + z * h], -1)
    b.grid(P, 'goldface', P.reshape(-1, 3)[:, :2])

def face_group(k, med, R, cube):
    """one side: hinged panel carrying ring gear, medallion, four pinions, and the folded gate"""
    F = empty(f'face{k}', cube, rot=(0, 0, D(90 * k)))
    H = empty(f'hinge{k}', F, (0, HINGE_Y, HINGE_Z)); R[f'hinge{k}'] = H
    art = empty(f'panelart{k}', H, (0, 1.0 - SURF, .81), (D(90), 0, 0))          # art (x,y,z) -> right, up, out
    b = Buf()
    for g, z0, z1, c, m in spandrel(): b.layer(g, z0, z1, c, m)
    b.layer(box(-P, -P, P, P), -.082, -.070, .002, 'bronze')
    for sx in (1, -1):
        for sy in (1, -1): cyl(b, .0165, -.08, .010, .004, 'gold', mat4(t=(sx * C_PIN, sy * C_PIN, 0)))
    for x in (-.42, .42): cyl(b, .020, -.075, .075, .003, 'silver', mat4(Ry(PI / 2), (x, -.81, .045 - .0)))   # panel hinge knuckles
    for x in (-.42, .42): b.box(x - .07, -.81, .010, x + .07, -.775, .030, .003, 'silver')
    b.obj(f'panel{k}', art)
    R[f'ring{k}'] = layers(f'ringgear{k}', ring_gear(), art)
    b = Buf()
    for g, z0, z1, c, m in med(): b.layer(g, z0, z1, c, m)
    if med is med_sun: sun_face(b)
    R[f'med{k}'] = b.obj(f'medallion{k}', art, loc=(0, 0, 0))
    pm = None
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        o = layers(f'pinion{k}{i}', pinion(), art, (sx * C_PIN, sy * C_PIN, 0)) if pm is None else link(f'pinion{k}{i}', pm, art, (sx * C_PIN, sy * C_PIN, 0))
        pm = o.data; R[f'pin{k}{i}'] = o
    ins = empty(f'inside{k}', art, (0, 0, -.082), (0, PI, 0))
    layers(f'court{k}', panel_inside(('lacquer', 'enamel', 'lacquer', 'enamel')[k]), ins)
    ge = empty(f'gatepivot{k}', ins, (0, -.10, .036)); R[f'gate{k}'] = ge
    gt = gate(); b = Buf()
    for g, z0, z1, c, m in gt['plate'] + gt['front']: b.layer(g, z0 - .010, z1 - .010, c, m, floor=True)
    for g, z0, z1, c, m in gt['front']:                                          # ornament on the back as well
        b.layer(mirx(g), z0 - .010, z1 - .010, c, m, mat4(Ry(PI), (0, 0, .008)))
    cyl(b, .013, -.52, .52, .003, 'silver', mat4(Ry(PI / 2), (0, 0, 0)))
    b.obj(f'gate{k}_mesh', ge)
    # keystone and quarter-turn latches live on the frame
    ks = layers(f'keystone{k}', keystone(), None); ks.parent = F; ks.location = (0, -1.0, .80); ks.rotation_euler = (D(90), 0, 0); R[f'key{k}'] = ks
    lm = None
    for i, (sx, z) in enumerate(((-1, .38), (-1, -.38), (1, .38), (1, -.38))):
        o = layers(f'latch{k}{i}', latch(), F) if lm is None else link(f'latch{k}{i}', lm, F)
        lm = o.data; o.location = (sx * .835, -1.011, z); o.rotation_euler = (D(90), 0 if sx > 0 else PI, 0); R[f'latch{k}{i}'] = o

def frame(cube):
    ch = [(1, .90), (.90, 1), (-.90, 1), (-1, .90), (-1, -.90), (-.90, -1), (.90, -1), (1, -.90)]
    sq = Polygon(ch).difference(box(-.80, -.80, .80, .80)); b = Buf()
    b.layer(sq, .80, 1.0, .006, 'wood', floor=True)
    M = mat4(Rx(PI)); b.layer(sq, .80, 1.0, .006, 'wood', M, floor=True)
    post = Polygon([(.80, .80), (1, .80), (1, .90), (.90, 1), (.80, 1)])
    for i in range(4): b.layer(rot(post, 90 * i), -.80, .80, 0, 'wood')
    b.layer(box(-.80, -.80, .80, .80), -.92, -.82, .002, 'wood')
    tb, bb, ps, lt = beam_strip(-.895, .895, .20, 5, .092), beam_strip(-.895, .895, .20, 6), beam_strip(-.795, .795, .10, 8), beam_strip(-.795, .795, .19, 12)
    disc = [(ring(.030, .062, 40), 0, .010, .003, 'gold'), (star(5, .030, .0125), 0, .010, .002, 'silver')]
    for i in range(4):
        W = mat4(Rz(D(90 * i))) @ mat4(Rx(PI / 2), (0, -1.0, 0))
        for g, z0, z1, c, m in tb: b.layer(tr(g, 0, .80), z0, z1, c, m, W)
        for g, z0, z1, c, m in bb: b.layer(tr(g, 0, -1.0), z0, z1, c, m, W)
        for g, z0, z1, c, m in ps:
            for x in (.80, -.90): b.layer(tr(rot(g, 90), x + .10, 0), z0, z1, c, m, W)
        T = mat4(Rz(D(90 * i)), (0, 0, 1.0))
        for g, z0, z1, c, m in lt: b.layer(tr(g, 0, -.995), z0, z1, c, m, T)
        for g, z0, z1, c, m in disc: b.layer(tr(g, .885, .885), z0, z1, c, m, T)
        for x in (-.42 - .09, -.42 + .09, .42 - .09, .42 + .09):                  # hinge ears on the bottom rail
            cyl(b, .020, -.018, .018, .003, 'gold', mat4(Rz(D(90 * i))) @ mat4(Ry(PI / 2), (x, -1.0, -.81)))
        E = mat4(Rz(D(45 + 90 * i)))                                               # prong brackets on the corners
        for t in (-.076, .054): b.box(1.325, t, .885, 1.405, t + .022, .975, .005, 'silver', E)
        cyl(b, .013, -.085, .085, .003, 'gold', E @ mat4(Rx(PI / 2), (PRONG_R, 0, PRONG_Z)))
        ball(b, .055, 'gold', mat4(t=(.80 * (1 if i in (0, 3) else -1), .80 * (1 if i < 2 else -1), -.985)))
    b.obj('frame', cube)
    layers('court_floor', base_art(), cube, (0, 0, -.80))

def lid(R, cube):
    L = empty('lid', cube, (0, 0, SURF))
    b = Buf(); hole = circ(R_HOLE / math.cos(PI / 8) + .002, n=200)
    for g, z0, z1, c, m in spandrel(): b.layer(g, z0, z1, c, m)
    b.layer(box(-P, -P, P, P).difference(hole), -.095, -.070, .002, 'bronze', floor=True)
    b.layer(ring(R_HOLE / math.cos(PI / 8) + .012, .626), -.07, -.001, .003, 'silver')
    for sx in (1, -1):
        for sy in (1, -1): cyl(b, .0165, -.08, .010, .004, 'gold', mat4(t=(sx * C_PIN, sy * C_PIN, 0)))
    for i in range(16):
        a = D(22.5 * i); z = .014 if i % 2 == 0 else -.020
        for t in (-.10, .10): cyl(b, .0075, -.020, .020, .002, 'gold', mat4(Rz(a)) @ mat4(Rx(PI / 2), (R_HOLE + .003, t, z)), 12)
    b.obj('lidplate', L)
    R['ring4'] = layers('lid_ringgear', lid_ring(), L)
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        R[f'pin4{i}'] = link(f'pinion4{i}', bpy.data.objects['pinion00'].data, L, (sx * C_PIN, sy * C_PIN, 0))
    # petals: local +y points at the axis, hinge on local x
    for nm, art, ph, z in (('petA', petal_top, 0, .014), ('petB', petal_low, 22.5, -.020)):
        me = None
        for i in range(8):
            a = D(ph + 45 * i)
            if me is None:
                up, dn = art(); bb = Buf()
                for g, z0, z1, c, m in up: bb.layer(g, z0, z1, c, m, floor=True)
                for g, z0, z1, c, m in dn: bb.layer(mirx(g), z0, z1, c, m, mat4(Ry(PI)))
            o = bb.obj(f'{nm}{i}', L) if me is None else link(f'{nm}{i}', me, L)
            me = o.data; o.location = (R_HOLE * math.cos(a), R_HOLE * math.sin(a), z); o.rotation_euler = (0, 0, a + PI / 2); R[f'{nm}{i}'] = o

def gyro(R, cube):
    """beehive stupa lift, gimbal rings, inner cube, seer stone, crown boss"""
    for i in range(TIERS):
        r = .540 - .0735 * i; z1, z0 = TOP0, TOP0 - .232
        n = 4; w = (z1 - z0 - .012) / n; prof = [(r - .045, z0)]
        for j in range(n):
            for t in np.linspace(-80, 80, 7): prof.append((r - .020 + .020 * math.cos(D(t)), z0 + .006 + w * (j + .5) + w * .5 * math.sin(D(t))))
        inn = r - .0735 + .004 if i < TIERS - 1 else 1e-3
        prof += [(r - .024, z1), (inn, z1), (inn, z1 - .012), (r - .045, z1 - .012)]
        b = Buf(); b.lathe(prof, 144, 'goldrope', closed=i < TIERS - 1)
        ann(b, inn + .004, r - .026, z1 - .002, z1 + .004, .0015, 'silver')
        if i == 0:                                                                # the skep doorway, on the front tier
            pass
        R[f'tier{i}'] = b.obj(f'beehive_tier{i}', cube, smooth=50)
    G = empty('gyro', cube); R['gyro'] = G
    r0, r1 = GYRO['r2']; w = .040
    O2 = empty('ring2_pivot', G); R['ring2'] = O2
    V = mat4(Rx(PI / 2)); b = Buf(); ann(b, r0, r1, -w, w, .006, 'silverh', V)
    for s in (0, PI):
        S = V @ mat4(Rx(s))
        b.layer(fit_ring(MANI * 22, TIB, r0 + .009, r1 - .009, 90, 360), w, w + .004, .001, 'gold', S)
        b.layer(U([ring(r0 + .003, r0 + .007), ring(r1 - .007, r1 - .003)]), w, w + .005, .0015, 'gold', S)
    cyl(b, .030, -.585, -.520, .006, 'gold'); ball(b, .036, 'silver', mat4(t=(0, 0, -.545)))
    cyl(b, .022, .520, .900, .004, 'gold')
    for z in (.60, .68, .76): ann(b, .010, .040, z - .010, z + .010, .006, 'silver')
    for s in (1, -1): cyl(b, .026, -.022, .022, .004, 'gold', mat4(Ry(PI / 2), (s * (r0 - .008), 0, 0)))
    b.obj('ring2', O2)
    O1 = empty('ring1_pivot', O2); R['ring1'] = O1
    q0, q1 = GYRO['r1']; b = Buf(); ann(b, q0, q1, -.034, .034, .006, 'chased')
    for s in (0, PI):
        S = mat4(Rx(s))
        b.layer(U([beads((q0 + q1) / 2, 72, .0075), ring(q0 + .003, q0 + .007), ring(q1 - .007, q1 - .003)]), .034, .040, .002, 'silver', S)
    for s in (1, -1):
        cyl(b, .012, q1 - .004, r0 + .004, .002, 'silver', mat4(Ry(PI / 2 * s)))
        M = mat4(Rx(PI / 2), (0, s * (q0 + q1) / 2, 0))                            # Urim and Thummim: sun and moon lenses at the pivots
        ann(b, .046, .060, -.012, .012, .003, 'silver', mat4(t=(0, s * (q1 - .004 - .0), 0)) @ mat4(Rx(PI / 2)), 60)
        t = np.linspace(-1, 1, 9); b.lathe(np.c_[.0465 * np.sqrt(np.clip(1 - t ** 2, 1e-6, 1)), t * .013], 48, 'crystal', mat4(t=(0, s * (q1 - .004), 0)) @ mat4(Rx(PI / 2)))
        cyl(b, .010, .120, q0 + .004, .002, 'silver', mat4(Rx(-PI / 2 * s)))
    b.obj('ring1', O1)
    C = empty('inner_pivot', O1); R['inner'] = C
    a, t = GYRO['a'], GYRO['wall']; me = None; art = octant_face(a - .0015)
    b = Buf()
    b.box(.0015, .0015, a - t, a, a, a, .003, 'goldfine'); b.box(a - t, .0015, .0015, a, a, a - t - .001, .003, 'goldfine'); b.box(.0015, a - t, .0015, a - t - .001, a, a - t - .001, .003, 'goldfine')
    cyc = [mat4(np.eye(3), (0, 0, a)), mat4(np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]]), (a, 0, 0)), mat4(np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]]), (0, a, 0))]
    for M in cyc:
        for g, z0, z1, c, m in art: b.layer(tr(g, .0015, .0015), z0 * .6, z1 * .6, c * .6, m, M)
    b.layer(box(.004, .004, a - t - .004, a - t - .004), 0, .002, 0, 'goldfine', mat4(np.diag([1, 1, -1.]) @ np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1.]]), (0, 0, a - t - .0005)))
    ball(b, .016, 'gold', mat4(t=(a - t - .006,) * 3), 16)
    o0 = b.obj('octant0', C)
    for i in range(8):
        s = (1 if i & 1 == 0 else -1, 1 if i & 2 == 0 else -1, 1 if i & 4 == 0 else -1)
        o = o0 if i == 0 else link(f'octant{i}', o0.data, C)
        o.scale = s; R[f'oct{i}'] = o
        b = Buf(); cyl(b, .0075, 0, .5, .001, 'silver', n=12); cyl(b, .0110, 0, .30, .002, 'gold', n=12); d = np.array(s) / math.sqrt(3)
        rd = b.obj(f'rod{i}', C); rd.rotation_mode = 'QUATERNION'
        from mathutils import Vector
        rd.rotation_quaternion = Vector(d).to_track_quat('Z', 'Y'); R[f'rod{i}'] = rd
    b = Buf(); s = GYRO['stone']; tt = np.linspace(-PI / 2 + .01, PI / 2 - .01, 40)
    b.lathe(np.c_[s * .86 * np.cos(tt) * (1 - .10 * np.sin(tt)), s * np.sin(tt)], 72, 'stone')
    R['stone'] = b.obj('seer_stone', C, smooth=80)
    b = Buf()
    for M in (np.eye(3), Rx(PI / 2), Ry(PI / 2)):                                  # sheets of light in the three slit planes
        n = 64; q = np.linspace(0, 2 * PI, n, endpoint=False); rr = [.15, .4, .8, 1.5]
        V = np.concatenate([np.c_[x * np.cos(q), x * np.sin(q), 0 * q] for x in rr]) @ M.T; j = np.arange(n); j2 = (j + 1) % n
        b.add(V, [f for i in range(3) for f in zip(i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j)], 'rays')
    ry = b.obj('light_sheets', C); R['rays'] = ry
    ry.visible_shadow = False; ry.visible_diffuse = False
    # crown boss with an eight-leaf iris
    B = empty('boss', G, (0, 0, SURF)); R['boss'] = B
    b = Buf(); ap = .105
    b.lathe([(ap, -.02), (R_BOSS - .010, -.02), (R_BOSS, -.012), (R_BOSS, -.004), (R_BOSS - .004, 0), (ap, 0)], 128, 'gold')
    b.lathe([(R_BOSS - .02, -.02), (R_BOSS - .012, -.048), (.10, -.062), (.022, -.07)], 96, 'silverh')
    ann(b, .220, .285, -.052, -.040, .003, 'gold')                                 # skirt under the petal tips
    for g, z0, z1, c, m in boss_top(ap): b.layer(g, z0, z1, c, m)
    cyl(b, .100, -.060, -.050, .002, 'ember', n=48)
    b.obj('crown', B)
    bl, rp = iris_blade(ap + .003, R_BOSS - .038, 122); me = None
    for i in range(8):
        a = 2 * PI * i / 8
        o = layers(f'iris{i}', [(bl, 0, .0022, .0006, 'silverh'), (outline(bl, .006), .0022, .0030, 0, 'gold')], B, floor=True) if me is None else link(f'iris{i}', me, B)
        me = o.data; o.location = (rp * math.cos(a), rp * math.sin(a), -.036 + .0034 * (i % 8) * .5); o.rotation_euler = (0, 0, a); R[f'iris{i}'] = o

def prongs(R, cube):
    ms = []
    for s, (L, w0, w1) in enumerate(zip(PRONG_L, (.104, .092, .080), (.092, .080, .050))):
        b = Buf(); t = .062
        half = [(w0 / 2, .035), (w0 / 2, .10), (w0 * .36, .14), (w0 * .36, .20), ((w0 + w1) * .27, .24), (w1 * .5, L - .10), (w1 * .36, L - .07), (w1 * .36, L - .035)] if s < 2 else \
               [(w0 / 2, .035), (w0 / 2, .10), (w0 * .36, .14), (w0 * .36, .20), (w0 * .5, .25), (w0 * .46, .38), (w0 * .22, L - .10), (.012, L - .035), (0, L)]
        shp = sym(half) if s == 2 else Polygon(half + [(-x, y) for x, y in half[::-1]])
        M = mat4(np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0.]]))                     # art x->tangent(y), art y->length(z), art z->radial(x)
        b.layer(shp, -t / 2, t / 2, .010, 'gold', M, floor=True)
        for sg in (1, -1):
            S = M @ mat4(np.diag([1, 1, sg]).astype(float))
            pat = shp.buffer(-.014).difference(U([box(-.1, .09, .1, .25)]))
            b.layer(outline(shp.buffer(-.008), .006), t / 2, t / 2 + .003, .001, 'silver', S)
            f = scrollfill(pat.intersection(box(.001, 0, 1, 1)), .03, .008, .002, 3 + s, .006, 60)
            b.layer(U([f, mirx(f)]), t / 2, t / 2 + .003, .001, 'silver', S)
        for z in (.115, .17, .225): b.box(-t / 2 - .003, -w0 * .43, z - .012, t / 2 + .003, w0 * .43, z + .012, .006, 'silver')
        cyl(b, .034, -w0 * .30, w0 * .30, .005, 'gold', mat4(Rx(PI / 2)))
        cyl(b, .013, -w0 * .56, w0 * .56, .003, 'silver', mat4(Rx(PI / 2)))
        if s < 2:
            for q in (-1, 1): b.box(-.024, q * w1 * .5 - .011, L - .075, .024, q * w1 * .5 + .011, L + .030, .005, 'silver')
        ms.append(b)
    data = [None] * 3
    for i in range(4):
        E = empty(f'corner{i}', cube, (0, 0, 0), (0, 0, D(45 + 90 * i))); par = E
        for s in range(3):
            loc = (PRONG_R, 0, PRONG_Z) if s == 0 else (0, 0, PRONG_L[s - 1])
            J = empty(f'prong{i}{s}', par, loc); J.rotation_euler = (0, PI if s == 0 else 0, 0); R[f'prong{i}{s}'] = J
            if data[s] is None: data[s] = ms[s].obj(f'prongmesh{i}{s}', J).data
            else: link(f'prongmesh{i}{s}', data[s], J)
            par = J

def build():
    materials.make(); R = {}
    layers('floor_mandala', floor_art())
    b = Buf(); b.layer(circ(7.4, n=200), -.05, 0, .01, 'floor'); b.obj('floor')
    cube = empty('CUBE', None, (0, 0, FEET)); R['cube'] = cube
    frame(cube)
    for k, m in enumerate((med_sun, med_hive, med_palace, med_circle)): face_group(k, m, R, cube)
    lid(R, cube); gyro(R, cube); prongs(R, cube)
    return R
