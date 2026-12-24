"""Polygon layers -> chamfered relief meshes; lathes, boxes and small solids. No Blender modifiers."""
import bpy, math
import numpy as np
import mapbox_earcut as earcut
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from art2d import polys

COLL = None
MATS = {}

class Buf:
    """accumulates vertices/faces for one object with several materials"""
    def __init__(s): s.v, s.f, s.m, s.n, s.uv, s.slots = [], [], [], 0, [], []
    def slot(s, mat):
        if mat not in s.slots: s.slots.append(mat)
        return s.slots.index(mat)
    def add(s, v, faces, mat, uv=None):
        v = np.asarray(v, float); k = s.slot(mat)
        s.v.append(v); s.uv.append(v[:, :2] if uv is None else np.asarray(uv, float))
        for f in faces: s.f.append(np.asarray(f) + s.n); s.m.append(k)
        s.n += len(v)

    def layer(s, geom, z0, z1, b, mat, M=None, floor=False):
        for p in polys(geom):
            p = p.simplify(.00018)
            if p.is_empty or p.area < 1e-7: continue
            for q in polys(p): s._ext(orient(q, 1.0), z0, z1, b, mat, M, floor)

    def _ext(s, p, z0, z1, b, mat, M, floor):
        rings = [np.array(r.coords)[:-1] for r in [p.exterior] + list(p.interiors)]
        rings = [r for r in rings if len(r) >= 3]
        if not rings: return
        for bb in (b, b * .5, b * .25, 0):
            ins = [_inset(r, bb) for r in rings] if bb else rings
            if not bb: break
            q = Polygon(ins[0], ins[1:])
            if q.is_valid and q.area > .15 * p.area and all(_same(r, i) for r, i in zip(rings, ins)): break
        b = bb
        flat = np.vstack(ins); ends = np.cumsum([len(r) for r in ins]).astype(np.uint32)
        tri = earcut.triangulate_float64(flat, ends).reshape(-1, 3)
        N = len(flat); out = np.vstack(rings)
        V = [np.c_[flat, np.full(N, z1)]]; UV = [flat]; F = [tuple(t) for t in tri]
        V.append(np.c_[out, np.full(N, z1 - b)]); V.append(np.c_[out, np.full(N, z0)]); UV += [out, out + .013]
        o = 0
        for r in rings:
            n = len(r); i = np.arange(n) + o; j = np.roll(i, -1)
            if b: F += list(zip(N + i, N + j, j, i))
            else: F += list(zip(N + i, N + j, j, i)) if z1 - b != z1 else []
            top = N if b else 0
            F += list(zip(2 * N + i, 2 * N + j, top + j, top + i))
            o += n
        if floor: F += [tuple(2 * N + t[::-1]) for t in tri]
        V = np.vstack(V)
        if M is not None: V = V @ M[:3, :3].T + M[:3, 3]
        s.add(V, F, mat, np.vstack(UV))

    def lathe(s, prof, n, mat, M=None, closed=False):
        """revolve (r,z) profile about z"""
        prof = np.array(prof, float); k = len(prof)
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        V = np.stack([np.outer(prof[:, 0], np.cos(a)), np.outer(prof[:, 0], np.sin(a)), np.repeat(prof[:, 1:2], n, 1)], -1).reshape(-1, 3)
        ln = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]
        uv = np.stack([np.repeat((a / (2 * np.pi) * 2 * np.pi * prof[:, 0].max())[None], k, 0), np.repeat(ln[:, None], n, 1)], -1).reshape(-1, 2)
        F = []
        for i in range(k if closed else k - 1):
            i2 = (i + 1) % k; j = np.arange(n); j2 = np.roll(j, -1)
            F += list(zip(i * n + j, i * n + j2, i2 * n + j2, i2 * n + j))
        if M is not None: V = V @ M[:3, :3].T + M[:3, 3]
        s.add(V, F, mat, uv)

    def box(s, x0, y0, z0, x1, y1, z1, b, mat, M=None):
        """box chamfered on all twelve edges"""
        lo, hi = np.array([x0, y0, z0]), np.array([x1, y1, z1]); V, F = [], []
        idx = {}
        for sx in (0, 1):
            for sy in (0, 1):
                for sz in (0, 1):
                    c = np.where([sx, sy, sz], hi, lo).astype(float); d = np.where([sx, sy, sz], -b, b)
                    for ax in range(3):
                        q = c + d; q[ax] = c[ax]; idx[sx, sy, sz, ax] = len(V); V.append(q)
        def quad(ks): F.append([idx[k] for k in ks])
        for ax in range(3):
            u, w = (ax + 1) % 3, (ax + 2) % 3
            for e in (0, 1):
                ks = []
                for a_, b_ in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    c = [0] * 3; c[ax] = e; c[u] = a_; c[w] = b_; ks.append((*c, ax))
                quad(ks if e else ks[::-1])
        for ax in range(3):
            u, w = (ax + 1) % 3, (ax + 2) % 3
            for a_ in (0, 1):
                for b_ in (0, 1):
                    def k(e, f): c = [0] * 3; c[ax] = e; c[u] = a_; c[w] = b_; return (*c, f)
                    ks = [k(0, u), k(1, u), k(1, w), k(0, w)]
                    quad(ks if a_ != b_ else ks[::-1])
        for c in [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]:
            ks = [(*c, 0), (*c, 1), (*c, 2)]
            quad(ks if sum(c) % 2 else ks[::-1])
        V = np.array(V); uv = np.c_[V[:, 0] + V[:, 1], V[:, 2] + V[:, 1]]
        if M is not None: V = V @ M[:3, :3].T + M[:3, 3]
        s.add(V, F, mat, uv)

    def grid(s, P, mat, uv=None):
        """height field from an (ny,nx,3) point array"""
        ny, nx, _ = P.shape; i = np.arange(ny * nx).reshape(ny, nx)
        F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        s.add(P.reshape(-1, 3), F, mat, uv)

    def obj(s, name, parent=None, smooth=35, loc=None):
        me = bpy.data.meshes.new(name)
        V = np.vstack(s.v).astype(np.float32); UV = np.vstack(s.uv).astype(np.float32)
        ln = np.array([len(f) for f in s.f], np.int32); L = np.concatenate(s.f).astype(np.int32)
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
        me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L)
        me.polygons.add(len(ln)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(ln)[:-1]].astype(np.int32))
        me.polygons.foreach_set('material_index', np.array(s.m, np.int32))
        me.update(calc_edges=True); me.validate()
        if len(me.loops) == len(L):
            me.uv_layers.new(name='UV').data.foreach_set('uv', UV[L].ravel())
        for m in s.slots: me.materials.append(MATS[m])
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth))
        return link(name, me, parent, loc)

def link(name, me, parent=None, loc=None, rot=None):
    o = bpy.data.objects.new(name, me); (COLL or bpy.context.scene.collection).objects.link(o)
    o.parent = parent; o.rotation_mode = 'XYZ'
    if loc is not None: o.location = loc
    if rot is not None: o.rotation_euler = rot
    return o

def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = link(name, None, parent, loc, rot); o.empty_display_size = .1
    return o

def _inset(r, b):
    """mitred inward offset of a ring (solid on the left of travel)"""
    d1 = r - np.roll(r, 1, 0); d2 = np.roll(r, -1, 0) - r
    d1 /= np.maximum(np.linalg.norm(d1, axis=1, keepdims=True), 1e-12); d2 /= np.maximum(np.linalg.norm(d2, axis=1, keepdims=True), 1e-12)
    n1 = np.c_[-d1[:, 1], d1[:, 0]]; n2 = np.c_[-d2[:, 1], d2[:, 0]]
    m = n1 + n2; l = np.linalg.norm(m, axis=1, keepdims=True); m /= np.maximum(l, 1e-9)
    c = np.maximum((m * n1).sum(1, keepdims=True), .45)
    return r + m * b / c

def _same(r, i):
    a = lambda q: .5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
    return a(r) * a(i) > 0

def layers(name, L, parent=None, loc=None, rot=None, smooth=35, floor=False):
    b = Buf()
    for g, z0, z1, c, m in L: b.layer(g, z0, z1, c, m, floor=floor)
    o = b.obj(name, parent, smooth, loc)
    if rot is not None: o.rotation_euler = rot
    return o

def mat4(R=np.eye(3), t=(0, 0, 0)):
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = t; return M

def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
