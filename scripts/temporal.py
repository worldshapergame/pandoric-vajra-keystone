"""Exact-vector frame synthesis: fills the in-between frames and steadies the denoiser.
Cycles' Vector pass gives, per pixel, where the surface was one frame before (XY) and will be one frame after (ZW)."""
import numpy as np, cv2
_g = {}
def grid(h, w):
    if (h, w) not in _g: _g[h, w] = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return _g[h, w]

def reach(img, v, it=4, back=None):
    """resample img as it looks after every pixel q moved by v(q); returns image and validity (fixed-point inverse of the flow)"""
    h, w = img.shape[:2]; X, Y = grid(h, w); vx, vy = v[..., 0], v[..., 1]
    qx, qy = X - vx, Y - vy
    for _ in range(it):
        ux = cv2.remap(vx, qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); uy = cv2.remap(vy, qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        qx, qy = X - ux, Y - uy
    ux = cv2.remap(vx, qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); uy = cv2.remap(vy, qx, qy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    err = np.abs(qx + ux - X) + np.abs(qy + uy - Y)
    ok = np.exp(-(err / .6) ** 2) * ((qx >= 0) & (qx <= w - 1) & (qy >= 0) & (qy <= h - 1))
    out = cv2.remap(img, qx, qy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return np.maximum(out, 0), ok.astype(np.float32)

lum = lambda c: c @ np.array((.2126, .7152, .0722), np.float32)

def splat(v, z, k):
    """depth-ordered forward splat: which source motion lands on every pixel after k frames, and how deep"""
    h, w = z.shape; X, Y = grid(h, w); tx, ty = X + v[..., 0] * k, Y + v[..., 1] * k
    zb = np.full(h * w, np.inf, np.float32); ix = np.full(h * w, -1, np.int64); src = np.arange(h * w)
    fx, fy = np.floor(tx).astype(np.int64), np.floor(ty).astype(np.int64); order = None
    T, S_, Z = [], [], []
    for ox in (0, 1):
        for oy in (0, 1):
            m = (np.abs(tx - fx - ox) < .75) & (np.abs(ty - fy - oy) < .75); a, b = fx + ox, fy + oy
            m &= (a >= 0) & (a < w) & (b >= 0) & (b < h); m = m.ravel()
            T.append((b * w + a).ravel()[m]); S_.append(src[m]); Z.append(z.ravel()[m])
    T, S_, Z = np.concatenate(T), np.concatenate(S_), np.concatenate(Z)
    o = np.argsort(-Z, kind='stable'); ix[T[o]] = S_[o]; zb[T[o]] = Z[o]                                  # nearest written last
    return ix.reshape(h, w), zb.reshape(h, w)

def carry(F, side, k):
    """frame F = (rgb, vec, z) moved k frames forward (side=1) or back (side=0) -> colour, depth, trust"""
    v = F[1][..., 2:] if side else F[1][..., :2]
    zm = cv2.medianBlur(F[2], 5); v = np.dstack([cv2.medianBlur(v[..., 0].copy(), 5), cv2.medianBlur(v[..., 1].copy(), 5)])     # edge pixels average two surfaces: snap them to one
    near = cv2.erode(zm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (SOIL, SOIL))); soiled = zm - near > .012 * near                  # ground beside a nearer edge carries its soft fringe
    ix, zb = splat(v, np.where(soiled, zm + 1000, zm).astype(np.float32), k); h, w = zb.shape; X, Y = grid(h, w)
    empty = ix < 0; ix = np.where(empty, np.arange(h * w).reshape(h, w), ix); soft = ~empty & (zb > 900)
    vv = v.reshape(-1, 2)[ix]; c = cv2.remap(F[0], X - vv[..., 0] * k, Y - vv[..., 1] * k, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return np.maximum(c, 0), np.where(empty, 1e6, np.where(soft, zb - 1000, zb)).astype(np.float32), np.where(empty, 1e-5, np.where(soft, .01, 1)).astype(np.float32)

def between(A, B, k, n):
    """frame k of n steps between rendered frames A and B: the front surface wins, uncovered ground comes from whichever frame sees it clean"""
    a, za, ta = carry(A, 1, k); b, zb, tb = carry(B, 0, n - k); t = k / n
    wa, wb = ta * (1 - t), tb * t; both = (ta > .5) & (tb > .5)
    wa = np.where(both & (zb < za * .985), 0, wa).astype(np.float32); wb = np.where(both & (za < zb * .985), 0, wb).astype(np.float32)
    s = wa + wb; m = cv2.GaussianBlur(wa / s, (0, 0), .8)[..., None]; c = a * m + b * (1 - m)
    if TIDY: c = fill(c, np.maximum(ta, tb), np.minimum(np.where(ta > 1e-4, za, 1e6), np.where(tb > 1e-4, zb, 1e6)))
    return tidy(c, np.minimum(np.where(wa > 0, za, 1e6), np.where(wb > 0, zb, 1e6)).astype(np.float32)) if TIDY else c

TIDY, SOIL = True, 9
def fill(c, trust, z):
    """hairline cracks between surfaces that moved apart take the colour of the ground beside them, never of the bright edge in front"""
    bad = trust < 1e-4                                                          # cracks no source pixel landed on
    if not bad.any(): return c
    z = np.minimum(z, 100).astype(np.float32); far = cv2.dilate(np.where(bad, 0, z).astype(np.float32), np.ones((7, 7), np.uint8)); ok = (~bad & (z > .90 * far)).astype(np.float32); out = c.copy(); left = bad
    for sg in (1, 3, 9):
        w = cv2.GaussianBlur(ok, (0, 0), sg); q = cv2.GaussianBlur(c * ok[..., None], (0, 0), sg) / np.maximum(w, 1e-6)[..., None]; hit = left & (w > .02); out[hit] = q[hit]; left = left & ~hit
        if not left.any(): break
    return out

def tidy(c, z):
    """stray pixels gather only where one surface passes in front of another: smooth the outline there, leave everything else alone"""
    z = cv2.medianBlur(np.minimum(z, 100), 5); k = np.ones((3, 3), np.uint8); e = (cv2.dilate(z, k) - cv2.erode(z, k) > .02 * z).astype(np.float32)
    e = np.clip(cv2.GaussianBlur(cv2.dilate(e, k), (0, 0), 1.0) * 1.3, 0, 1)[..., None]; q = cv2.medianBlur(cv2.medianBlur(c.astype(np.float32), 3), 3)
    return c * (1 - e) + (.35 * q + .65 * cv2.GaussianBlur(q, (0, 0), .7)) * e

def steady(cur, prev, nxt, dp, dn, amount=.7):
    """blend the reprojected neighbours into a rendered frame wherever they agree with it"""
    c = cur[0]; acc = c.copy(); W = np.ones(c.shape[:2], np.float32); lc = cv2.GaussianBlur(np.log1p(4 * lum(c)), (0, 0), 1.6)
    for nb, d, past in ((prev, dp, True), (nxt, dn, False)):
        if nb is None: continue
        q, ok = reach(nb[0], (nb[1][..., 2:] if past else nb[1][..., :2]) * d)
        w = amount * ok * np.exp(-(np.abs(cv2.GaussianBlur(np.log1p(4 * lum(q)), (0, 0), 1.6) - lc) / .10) ** 2)
        acc += q * w[..., None]; W += w
    return acc / W[..., None]

def load(path):
    import OpenEXR, zlib
    p = OpenEXR.File(path + '.c.exr').parts[0].channels; c = p['RGB'].pixels if 'RGB' in p else np.stack([p[k].pixels for k in 'RGB'], -1); h, w = c.shape[:2]
    d = np.frombuffer(zlib.decompress(open(path + '.v.z', 'rb').read()), np.int16).reshape(5, h, w); q = np.cumsum(np.cumsum(d, 1, dtype=np.int16), 2, dtype=np.int16)
    return np.nan_to_num(c.astype(np.float32)), np.moveaxis(q[:4], 0, -1).astype(np.float32) / 32, np.exp2(q[4].astype(np.float32) / 2048)
