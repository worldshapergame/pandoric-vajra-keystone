"""Stills for checking, taken from the finished MP4 itself: python3 scripts/stills.py film.mp4 images/
Names sort newest check first and say what each picture checks."""
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import film
mp4, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); S, C = film.S, film.CUE
FT = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'IMFeENrm28P.ttf'), 22)
def grab(t, w=1920):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', mp4, '-frames:v', '1', '-vf', f'scale={w}:-2:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return Image.frombytes('RGB', (w, len(r) // (3 * w)), r)
def tc(t): return '%d:%04.1f' % (t // 60, t % 60)
def sheet(times, cols, w, name):
    h = w * 9 // 16; rows = -(-len(times) // cols); im = Image.new('RGB', (cols * (w + 6) + 6, rows * (h + 32) + 6), (12, 10, 9)); d = ImageDraw.Draw(im)
    for i, (t, l) in enumerate(times): x, y = 6 + i % cols * (w + 6), 6 + i // cols * (h + 32); im.paste(grab(t, w).resize((w, h)), (x, y)); d.text((x + 4, y + h + 2), f'{tc(t)}  {l}', (196, 164, 108), FT)
    im.save(os.path.join(out, name), quality=88); print(name, im.size)
e = film.RENDER_LEN
sheet([(2.6, 'floor'), (6.2, 'title'), (10.0, 'orbit: sun wall'), (13.6, 'orbit: turning'), (17.8, 'sunstone lotus'), (20.9, 'keystone pressed'), (22.4, 'latch turning'), (25.8, 'ring drives pinion'), (30.6, 'all wheels turning'), (35.2, 'walls falling'), (39.4, 'walls down'), (43.6, 'three-axis gimbal'),
       (47.6, 'iris opening'), (51.6, 'lotus open'), (55.2, 'hive rising'), (60.0, 'prongs unfolding'), (62.9, 'tips meet'), (65.3, 'rings locked'), (69.6, 'the stone'), (72.8, 'gates rising'), (76.6, 'mandala from above'), (80.8, 'finished form'), (e + 5.0, 'end card'), (e + 10.6, 'fade out')], 4, 480, '01-final-film-contact-sheet.jpg')
sheet([(C['key'] + i * .26, '') for i in range(4)] + [(C['latch'] + i * .30, '') for i in range(4)] + [(24.5 + i / 6, '') for i in range(4)] + [(C['fold'][0] + .3 + i * 1.0, '') for i in range(4)] + [(41 + i * .7, '') for i in range(4)] + [(C['iris'] + .3 + i * 1.25, '') for i in range(4)] + [(C['rise0'] + .6 + i * 1.2, '') for i in range(4)]
      + [(C['prong'] + .5 + i * 1.25, '') for i in range(4)] + [(C['part'] + .1 + i * .9, '') for i in range(4)] + [(C['gate'] + .3 + i * .85, '') for i in range(4)], 4, 480, '02-motion-check-every-movement-in-4-steps.jpg')
for i, (t, n) in enumerate([(6.2, 'title-card-legible'), (13.0, 'orbit-cube-reads-as-one-object'), (17.8, 'sunstone-lotus-face-and-relief'), (20.9, 'keystone-seated-no-gaps'), (25.8, 'gear-teeth-mesh-with-no-overlap'), (37.0, 'walls-land-hinges-attached'), (43.6, 'gimbal-rings-clear-each-other'),
                            (51.4, 'lotus-petals-attached-iris-open'), (57.2, 'beehive-stupa-tower-seated'), (62.9, 'vajra-prong-tips-meet'), (69.6, 'core-light-not-blown-out'), (76.6, 'top-view-reads-as-mandala'), (80.8, 'final-form-gates-upright'), (e + 5.0, 'end-card-lore-readable')]):
    n = f'{i + 3:02d}-check-{n}.jpg'; grab(t).save(os.path.join(out, n), quality=86); print(n)
