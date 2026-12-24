"""Frame renderer. Previews: PNG. Finals: multilayer half EXR with motion vectors; skips frames already done.
blender -b film.blend -P scripts/render.py -- out_dir preview|final pct spp frame[,frame..] | shot[:step] ..."""
import bpy, sys, os, time, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film
a = sys.argv[sys.argv.index('--') + 1:]; out, mode, pct, spp = a[0], a[1], int(a[2]), int(a[3]); fr = []
for x in a[4:]:
    if x[0].isdigit(): fr += [int(q) for q in x.split(',')]
    else:
        n, _, st = x.partition(':'); s0, s1 = [film.frame(q) for q in film.SHOTS[n]]; fr += sorted(set(list(range(s0, s1, int(st or 2))) + [s1 - 1]))
if os.environ.get('REVERSE'): fr = fr[::-1]                                                              # a second renderer can work toward the first from the other end
import numpy as np, OpenImageIO as oiio
def pack(src, dst):
    """multilayer EXR -> colour as a small half EXR, vectors and depth as delta-coded integers"""
    i = oiio.ImageInput.open(src); sp = i.spec(); a = i.read_image(oiio.FLOAT); n = [c.split('.', 1)[1] for c in sp.channelnames]; i.close()
    a = np.asarray(a).reshape(sp.height, sp.width, -1); g = lambda c: a[..., n.index(c)]
    rgb = np.stack([g('Combined.' + c) for c in 'RGB'], -1).astype(np.float32)
    o = oiio.ImageSpec(sp.width, sp.height, 3, oiio.HALF); o.attribute('compression', 'dwaa:30'); w = oiio.ImageOutput.create('x.exr'); w.open(dst + '.c.exr', o); w.write_image(rgb); w.close()
    v = np.stack([g('Vector.X'), -g('Vector.Y'), -g('Vector.Z'), g('Vector.W')], -1)                     # -> pixels, y down: motion to previous (xy) and next (zw) frame
    q = np.clip(np.round(v * 32), -32000, 32000).astype(np.int16); z = np.clip(np.round(np.log2(np.clip(g('Depth.Z' if 'Depth.Z' in n else 'Depth.V'), .05, 60)) * 2048), -32000, 32000).astype(np.int16)
    q = np.concatenate([q, z[..., None]], -1); d = np.diff(q, axis=1, prepend=np.zeros_like(q[:, :1])); d = np.diff(d, axis=0, prepend=np.zeros_like(d[:1]))
    open(dst + '.v.tmp', 'wb').write(zlib.compress(np.moveaxis(d, -1, 0).tobytes(), 3)); os.replace(dst + '.v.tmp', dst + '.v.z'); os.remove(src)   # the .v.z marks a finished frame
s = bpy.context.scene; r = s.render; r.resolution_percentage = pct; s.cycles.samples = spp; os.makedirs(out, exist_ok=True)
if mode == 'final':
    bpy.context.view_layer.use_pass_vector = True; bpy.context.view_layer.use_pass_z = True; f = r.image_settings
    f.file_format = 'OPEN_EXR_MULTILAYER'; f.color_mode = 'RGB'; f.color_depth = '16'; f.exr_codec = 'NONE'
else: r.image_settings.file_format = 'PNG'
ext = 'exr' if mode == 'final' else 'png'; T = time.time(); n = 0
for f_ in fr:
    p = f'{out}/{f_:04d}.{ext}'
    if os.path.exists(p if mode != 'final' else f'{out}/{f_:04d}.v.z'): continue
    t = time.time(); s.frame_set(f_); s.cycles.seed = f_; r.filepath = f'{out}/_tmp{os.getpid()}.{ext}'; bpy.ops.render.render(write_still=True); n += 1
    if mode == 'final': pack(f'{out}/_tmp{os.getpid()}.exr', f'{out}/{f_:04d}')
    else: os.replace(f'{out}/_tmp{os.getpid()}.{ext}', p)
    print(f'FRAME {f_} {film.shot_at(f_)} {time.time() - t:.1f}s avg {(time.time() - T) / n:.1f}s', flush=True)
