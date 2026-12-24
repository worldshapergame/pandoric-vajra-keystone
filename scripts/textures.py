"""Tileable surface textures (numpy only): python3 scripts/textures.py  ->  textures/*.png"""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures'); os.makedirs(OUT, exist_ok=True)
N = 1024
rng = np.random.default_rng(7)
fx, fy = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)

def noise(filt):
    f = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * filt).real
    return (f - f.mean()) / f.std()
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def n01(x): return (x - x.min()) / (x.max() - x.min())
def save(name, a): Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/{name}.png', optimize=True)

r = np.hypot(fx, fy) + 1e-6
band = lambda c, w: np.exp(-((r - c) / w) ** 2)
fbm = lambda p, lo=1: (r > lo) * r ** -p
# reticulated metal: worm pits etched into the plate (white = metal, black = pit)
save('retic', 1 - ss(noise(band(38, 9)) * .8 + noise(fbm(1.6)) * .55, 1.02, 1.30))
save('patina', n01(np.clip(noise(fbm(1.7)), -2.6, 2.6)))
aniso = np.exp(-(fx / 5) ** 2) * (np.abs(fy) > 6) * np.exp(-(fy / 300) ** 2)
save('brushed', n01(np.clip(noise(aniso) + .25 * noise(np.exp(-(r / 260) ** 2)), -3, 3)))
grain = noise(np.exp(-(fx / 4) ** 2) * (np.abs(fy) > 2) * np.exp(-(fy / 60) ** 2)); fine = noise(np.exp(-(fx / 14) ** 2) * np.exp(-((np.abs(fy) - 120) / 70) ** 2))
save('wood', np.clip(.52 + .16 * grain - .34 * ss(fine, .7, 1.7), 0, 1))
# hammered facets: periodic cellular distance
pts = rng.random((420, 2)) * N; yy, xx = np.mgrid[0:N:2, 0:N:2]; d = np.full(xx.shape, 1e9)
for px, py in pts:
    dx = np.abs(xx - px); dx = np.minimum(dx, N - dx); dy = np.abs(yy - py); dy = np.minimum(dy, N - dy); d = np.minimum(d, dx * dx + dy * dy)
h = np.sqrt(d); save('hammer', n01(np.clip(np.kron(h, np.ones((2, 2))), 0, 34)))
u, v = np.meshgrid(np.arange(N) / N, np.arange(N) / N)
save('rope', .5 + .5 * np.sin(2 * np.pi * (24 * u + 8 * v)) * .8 + .1 * noise(band(200, 60)) * .3)
save('sand', n01(np.clip(noise(np.exp(-((r - 260) / 160) ** 2)), -3, 3)))
# painted studio that only the metals can see (equirectangular, linear)
az, el = np.meshgrid((np.arange(256) + .5) / 256, 1 - (np.arange(128) + .5) / 128); ph, th = (az - .5) * 2 * np.pi, (el - .5) * np.pi
V = np.stack([-np.cos(ph) * np.cos(th), np.sin(ph) * np.cos(th), np.sin(th)], -1); env = np.zeros((128, 256, 3)) + np.array((.050, .038, .026)) * (.35 + .65 * np.clip(V[..., 2:] * 2 + 1, 0, 1))
for d, c, p in (((-.5, -1, .55), (.62, .44, .25), 5), ((.9, -.75, .05), (.30, .035, .018), 4), ((.3, .8, .75), (.18, .23, .32), 4), ((0, 0, 1), (.30, .24, .16), 6), ((-1, .2, .15), (.16, .10, .05), 6)):
    d = np.array(d) / np.linalg.norm(d); env += np.maximum(V @ d, 0)[..., None] ** p * np.array(c)
save('studio', env)
# chased arabesque for broad plates
from art2d import scrollfill, box, polys, tr, U
S = scrollfill(box(0, 0, 1, 1), .12, .014, .006, 21, .01, 160)
im = Image.new('L', (2 * N, 2 * N), 0); dr = ImageDraw.Draw(im)
for p in polys(S):
    dr.polygon([(x * 2 * N, y * 2 * N) for x, y in p.exterior.coords], fill=255)
    for q in p.interiors: dr.polygon([(x * 2 * N, y * 2 * N) for x, y in q.coords], fill=0)
im.resize((N, N), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.3)).save(f'{OUT}/chased.png', optimize=True)
print('textures ok', os.listdir(OUT))
