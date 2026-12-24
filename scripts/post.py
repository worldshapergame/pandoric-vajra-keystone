"""Finishing: frame synthesis, halation, core shafts, vignette, grain, cards, AgX print LUT -> one intermediate MP4 per shot.
python3 scripts/post.py cube agx.npy out.cube | shot <render_dir> <cube> <out_dir> <shot> | still <render_dir> <cube> out.png frame"""
import sys, os, subprocess, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film, cards
from temporal import load, between, steady, grid
cv2.setNumThreads(1); W, H = 1920, 1080
GAIN = dict(floor=1.5, title=1.0, orbit=1.35, sun=1.12, key=1.25, gears=1.15, faces=1.3, shell=1.4, gimbal=1.45, lotus=1.2, hive=1.35, prongs=1.4, core=1.15, palace=1.35, final=1.35)

def frames(shot, rd):
    """every rendered frame of a shot; the ones between are synthesised"""
    a, b = [film.frame(x) for x in film.SHOTS[shot]]; fr = [f for f in range(a, b) if os.path.exists(f'{rd}/{f:04d}.v.z')]
    assert fr and fr[0] == a and fr[-1] == b - 1 and max(np.diff(fr)) <= 6, f'{shot}: frames missing'; return fr

def make_cube(src, dst):
    a = np.load(src); n = a.shape[0]; l = a @ np.array((.2126, .7152, .0722)); s = l[..., None]
    a = s + (a - s) * 1.08                                                    # slightly vintage print: warm lights, wine blacks
    a = np.clip(a, 0, 1); a = a + s * (1 - s) * np.array((.022, .004, -.030)) + (1 - s) ** 6 * np.array((.012, .007, .008)); a = np.clip(a, 0, 1)
    with open(dst, 'w') as f:
        f.write(f'LUT_3D_SIZE {n}\n'); f.write('\n'.join('%.5f %.5f %.5f' % tuple(v) for v in a.transpose(2, 1, 0, 3).reshape(-1, 3)))

def project(t, p):
    l, tg, lens, *_ = film.cam(t); l, tg, p = map(np.array, (l, tg, p)); f = (tg - l) / np.linalg.norm(tg - l); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); d = p - l
    k = lens / 36 * W / (d @ f); return W / 2 + d @ r * k, H / 2 - d @ u * k, k

rng = np.random.default_rng(11); GR = cv2.GaussianBlur(rng.standard_normal((H + 256, W + 256, 3)).astype(np.float32), (0, 0), .75); GR /= GR.std(); GR = .8 * GR.mean(2, keepdims=True) * 1.5 + .35 * GR
X, Y = grid(H, W); VIG = 1 - .50 * np.clip((((X - W / 2) / (W / 2)) ** 2 * .62 + ((Y - H / 2) / (H / 2)) ** 2 * .48), 0, 1.3) ** 1.35

def bloom(c, f, shot):
    """light spilling around bright parts, and the shafts from the stone, at quarter size"""
    t = f / film.FPS
    q = cv2.resize(c, (W // 4, H // 4), interpolation=cv2.INTER_AREA); hot = q * np.clip((q.max(2, keepdims=True) - .55) / 1.2, 0, 1); hot = np.minimum(hot, 6)
    glow = .085 * cv2.GaussianBlur(hot, (0, 0), 3) + .055 * cv2.GaussianBlur(hot, (0, 0), 11) * np.array((1.25, .85, .60), np.float32) + .045 * cv2.GaussianBlur(hot, (0, 0), 34) * np.array((1.5, .60, .32), np.float32)
    s = film.state(t) if shot in ('core', 'palace', 'final') else None
    if s and s['glow'] > .01:                                                 # shafts: streak the bright core outward from its own screen position
        x, y, k = [v / 4 for v in project(t, (0, 0, 1.03 + 1.122 * s['rise']))]; R = 420; m = cv2.GaussianBlur(np.minimum(hot, 3), (0, 0), 1)
        m = m * np.exp(-((X[:H // 4, :W // 4] - x) ** 2 + (Y[:H // 4, :W // 4] - y) ** 2) / (.34 * k) ** 2)[..., None]                      # only the stone throws light, not every highlight near it
        pol = cv2.warpPolar(m, (R, 1440), (x, y), R, cv2.WARP_POLAR_LINEAR | cv2.WARP_FILL_OUTLIERS); acc = np.zeros_like(pol[:, 0]); out = np.empty_like(pol)
        for i in range(R): acc = acc * .984 + pol[:, i] * .016; out[:, i] = acc
        out = cv2.GaussianBlur(out, (0, 0), 1.2); ray = cv2.warpPolar(out, (W // 4, H // 4), (x, y), R, cv2.WARP_POLAR_LINEAR | cv2.WARP_FILL_OUTLIERS | cv2.WARP_INVERSE_MAP)
        glow = glow + ray * np.array((1.0, .74, .42), np.float32) * .80 * s['glow']
    return glow

def finish(c, f, shot, spill=None):
    """linear picture -> log code values (uint16)"""
    t = f / film.FPS; c = c * GAIN.get(shot, 1); glow = bloom(c, f, shot)
    if spill is not None: glow = glow * float(np.clip(spill / max(glow.mean(), 1e-6), .6, 1.6))                                              # a few bright points decide the glow: carry its strength smoothly between rendered frames
    c = (c + cv2.resize(glow, (W, H), interpolation=cv2.INTER_CUBIC)) * VIG[..., None]
    if shot == 'title':
        a, b = film.SHOTS['title']; k = film.ramp(t, a, a + .6) * (1 - film.ramp(t, b - .5, b - .04)); v = film.ramp(t, a + .5, a + 1.4) * (1 - film.ramp(t, b - .8, b - .15)); g, al = cards.title_card((t - a) / (b - a))
        u = film.ramp(t, a, a + 1.0); c = cv2.GaussianBlur(c, (0, 0), .01 + 5 * u) * (1 - .90 * u) * k; c = c * (1 - al * v)[..., None] + g * v
    if shot == 'floor': c = c * (1 - film.ramp(t, film.SHOTS['floor'][1] - .45, film.SHOTS['floor'][1] - .04))
    if shot == 'orbit': c = c * film.ramp(t, film.SHOTS['orbit'][0], film.SHOTS['orbit'][0] + .7)
    return code(c, f)

def code(c, f):
    e = (np.log2(np.maximum(c, 0) + 2.0 ** -11) + 11) / 17; o = np.random.default_rng(f).integers(0, 256, 2)
    e = e + GR[o[0]:o[0] + H, o[1]:o[1] + W] * .0060 * np.clip(e * 2.4, .25, 1)
    return (np.clip(e, 0, 1) * 65535 + .5).astype(np.uint16)

def end_frames(only=None):
    for i in range(film.frame(film.END_CARD)) if only is None else [only]:
        t = i / film.FPS; g, al, l, la = cards.end_card(t / film.END_CARD); k = 1 - film.ramp(t, film.END_CARD - 1.6, film.END_CARD - .2)
        c = g * film.ramp(t, .2, 1.8) * k + l * (film.ramp(t, 1.2, 2.8) * k); q = cv2.GaussianBlur(cv2.resize(c, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 7)
        yield code(c + .10 * cv2.resize(q, (W, H)) * np.array((1.3, .8, .5), np.float32), 90000 + i)

def crisp(c):
    """how much fine detail the eye would see in a linear picture"""
    return float(cv2.Laplacian(cv2.GaussianBlur(tone(c), (0, 0), 1.0), cv2.CV_32F).std())

def tone(c): l = np.maximum(c, 0) @ np.array((.2126, .7152, .0722), np.float32); return np.sqrt(l / (l + .6))

def level(c, want):
    """give a synthesised frame the brightness that lies between the rendered frames around it, so light does not pulse"""
    c = np.maximum(c, 0); m = float(tone(c).mean())
    if m < 1e-5: return c
    return c * float(np.clip(1 + .04 * (want - m) / max(float(tone(c * 1.04).mean()) - m, 1e-6), .92, 1.08))

def match(c, want):
    """give a synthesised frame the same crispness as the rendered frames around it, so detail does not pulse"""
    s0 = crisp(c)
    if s0 < 1e-5: return c
    c = np.maximum(c, 0); l = np.log(c @ np.array((.2126, .7152, .0722), np.float32) + .02); hf = (l - cv2.GaussianBlur(l, (0, 0), .8))[..., None]                 # as a ratio: a sharper edge must not pull its dark side to pure black
    s1 = crisp(c * np.exp(.3 * hf)); return c * np.exp(float(np.clip(.3 * (want - s0) / max(s1 - s0, 1e-6), -.7, 1.2)) * hf)

def shot_frames(rd, shot):
    fr = frames(shot, rd); raw, done = {}, {}
    def get(i):
        if i not in raw: raw[i] = load(f'{rd}/{fr[i]:04d}')
        return raw[i]
    def clean(i):                                                                # a rendered frame steadied by its neighbours
        if i not in done:
            p, n = i > 0, i + 1 < len(fr); r = get(i)
            c = steady(r, get(i - 1) if p else None, get(i + 1) if n else None, fr[i] - fr[i - 1] if p else 0, fr[i + 1] - fr[i] if n else 0, .5); done[i] = (c, r[1], r[2]), np.array((crisp(c), tone(c).mean(), bloom(c * GAIN.get(shot, 1), fr[i], shot).mean()))
        return done[i]
    for i, f in enumerate(fr):
        for d in (raw, done):
            for k in [k for k in d if k < i - (d is raw)]: del d[k]                                                                            # only a few frames in memory at once
        A, sa = clean(i); yield f, finish(A[0], f, shot)
        if i + 1 < len(fr):
            n = fr[i + 1] - f
            if n > 1: B, sb = clean(i + 1)
            for k in range(1, n): w = sa + (sb - sa) * k / n; yield f + k, finish(level(match(between(A, B, k, n), w[0]), w[1]), f + k, shot, w[2])

def pipe(cube, args): return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', f'lut3d={cube}:interp=tetrahedral'] + args, stdin=subprocess.PIPE)

if __name__ == '__main__':
    np.seterr(invalid='raise')                                                 # a bad pixel must stop the job, not slip into the film
    a = sys.argv[1:]
    if a[0] == 'cube': make_cube(a[1], a[2])
    elif a[0] == 'still':
        f = int(a[4]); shot = film.shot_at(f); p = pipe(a[2], ['-frames:v', '1', a[3]]); p.stdin.write((next(end_frames(f - film.NF)) if f >= film.NF else finish(load(f'{a[1]}/{f:04d}')[0], f, shot)).tobytes()); p.stdin.close(); p.wait()
    else:
        rd, cube, out, shot = a[1:5]; p = pipe(cube, ['-c:v', 'libx264', '-preset', 'veryfast', '-threads', '2', '-rc-lookahead', '10', '-crf', '10', '-pix_fmt', 'yuv444p10le', f'{out}/{shot}.tmp.mkv']); n = 0
        for x in (((0, y) for y in end_frames()) if shot == 'end' else shot_frames(rd, shot)): p.stdin.write(x[1].tobytes()); n += 1
        p.stdin.close(); assert p.wait() == 0; os.replace(f'{out}/{shot}.tmp.mkv', f'{out}/{shot}.mkv'); print('SHOT', shot, n, 'frames', flush=True)
