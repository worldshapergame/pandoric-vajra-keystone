"""Mechanism state -> transforms. Everything that moves is driven from this dictionary."""
import math, os
from build import *

REST = dict(turn=0, key=0, latch=0, gear=0, fold=(0, 0, 0, 0), gate=0, rise=0, r2=0, r1=0, rc=0, iris=0, petA=(0,) * 8, petB=(0,) * 8, lidgear=0, prong=0, curl=0, part=0, glow=0, rays=0, ember=0)
FOLD_MAX, IRIS_SHUT = 98.45, 66.0
MED_RATE = (0, 0, 0, -.5)         # the prayer-circle wheel counter-turns at half rate through a hidden reverting pair

def pose(p, t=None):
    """returns {object key: (location or None, euler or None, scale or None)}"""
    q = dict(REST); q.update(p); T = {}
    T['cube'] = (None, (0, 0, D(q['turn'])), None)
    for k in range(5):
        th = D(q['lidgear']) if k == 4 else D(q['gear']) * (1 if k % 2 == 0 else -1)
        T[f'ring{k}'] = (None, (0, 0, th), None)
        for i in range(4): T[f'pin{k}{i}'] = (None, (0, 0, D(15) - th * N_RING / N_PIN), None)
        if k < 4:
            T[f'med{k}'] = (None, (0, 0, th * MED_RATE[k]), None)
            T[f'hinge{k}'] = (None, (D(FOLD_MAX) * q['fold'][k], 0, 0), None)
            T[f'gate{k}'] = (None, (D(FOLD_MAX) * q['gate'], 0, 0), None)          # ends plumb on the tilted court
            T[f'key{k}'] = ((0, -1.006 - .042 * (1 - q['key']), .80), None, None)
            for i, sx in enumerate((-1, -1, 1, 1)):
                T[f'latch{k}{i}'] = (None, (D(90), (0 if sx > 0 else PI) + D(90) * q['latch'] * (1 if i % 2 == 0 else -1) * sx, 0), None)
    h = RISE * q['rise']
    for i in range(TIERS): T[f'tier{i}'] = ((0, 0, max(0, h - (TIERS - 1 - i) * STEP)), None, None)
    T['gyro'] = ((0, 0, h), None, None)
    T['ring2'] = (None, (0, 0, D(q['r2'])), None); T['ring1'] = (None, (D(q['r1']), 0, 0), None); T['inner'] = (None, (0, D(q['rc']), 0), None)
    d = .125 * q['part']
    for i in range(8):
        s = (1 if i & 1 == 0 else -1, 1 if i & 2 == 0 else -1, 1 if i & 4 == 0 else -1)
        T[f'oct{i}'] = (tuple(d * x for x in s), None, None)
        T[f'rod{i}'] = (None, None, (1, 1, (GYRO['a'] - GYRO['wall'] - .006 + d) * math.sqrt(3) / .5))
    for i in range(8):
        T[f'iris{i}'] = (None, (0, 0, 2 * PI * i / 8 + D(IRIS_SHUT) * (1 - q['iris'])), None)
        T[f'petA{i}'] = (None, (D(134) * q['petA'][i], 0, D(45 * i) + PI / 2), None)
        T[f'petB{i}'] = (None, (D(103) * q['petB'][i], 0, D(22.5 + 45 * i) + PI / 2), None)
    for i in range(4):
        T[f'prong{i}0'] = (None, (0, PI * (1 - q['prong']), 0), None)
        T[f'prong{i}1'] = (None, (0, -D(45) * q['curl'], 0), None)
        T[f'prong{i}2'] = (None, (0, -D(41) * q['curl'], 0), None)
    return T

def apply(R, p):
    for k, (l, e, s) in pose(p).items():
        o = R[k]
        if l is not None: o.location = l
        if e is not None: o.rotation_euler = e
        if s is not None:
            o.scale = s
    q = dict(REST); q.update(p)
    for m, n in (('stone', 'glow'), ('rays', 'rays'), ('ember', 'ember')):
        bpy.data.materials[m].node_tree.nodes[n.upper()].outputs[0].default_value = q[n]
    if 'core' in R: R['core'].data.energy = q['glow'] * 50.0; R['core'].location = (0, 0, FEET + RISE * q['rise'])
    R['rays'].hide_render = q['rays'] <= 0

def light(name, loc, target, size, power, col, sy=None, spread=180):
    from mathutils import Vector
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size = size; l.size_y = sy or size; l.energy = power; l.color = col; l.spread = D(spread)
    o = link(name, l); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
    return o

def lights(R):
    from mathutils import Vector
    c = (0, 0, 1.1)
    light('key_gold', (-3.6, -5.2, 6.2), c, 2.2, 430, (1, .80, .54), spread=95)
    light('fill_red', (6.4, -1.0, 2.2), c, 3.0, 130, (1, .10, .05), 2.0)
    light('rim_silver', (2.4, 6.6, 5.6), c, 3.2, 360, (.66, .80, 1), 1.0)
    light('strip_front', (1.2, -7.5, 2.6), c, 4.6, 80, (1, .86, .68), .7)
    light('top_soft', (0, .3, 7.5), c, 2.6, 120, (1, .84, .62), spread=80)
    l = bpy.data.lights.new('core', 'POINT'); l.shadow_soft_size = .13; l.color = (1, .84, .58); l.energy = 0
    o = link('core', l); o.visible_camera = False; o.visible_glossy = False; R['core'] = o
    w = bpy.data.worlds.new('void'); w.use_nodes = True; bpy.context.scene.world = w
    t = w.node_tree; e = t.nodes.new('ShaderNodeTexEnvironment')              # a dim painted studio that only the metals can see
    e.image = bpy.data.images.load(os.path.join(materials.TEX, 'studio.png')); e.image.colorspace_settings.name = 'Non-Color'
    t.links.new(e.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = .8
    w.cycles_visibility.camera = False; w.cycles_visibility.diffuse = False; w.cycles_visibility.shadow = False; w.cycles.sampling_method = 'NONE'

def setup(w=1920, h=1080, spp=8, pct=100):
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; c = s.cycles
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, pct
    c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'; c.denoising_quality = 'FAST'; c.use_light_tree = False
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 1; c.transparent_max_bounces = 8; c.volume_bounces = 0
    c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = 1.0; c.sample_clamp_indirect = 3.0; c.sample_clamp_direct = 12.0
    r.use_persistent_data = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - High Contrast'; s.render.film_transparent = False
    r.fps = 24; r.threads_mode = 'AUTO'

def camera(R):
    d = bpy.data.cameras.new('cam'); o = link('cam', d); bpy.context.scene.camera = o; d.sensor_width = 36; d.clip_start = .01; d.clip_end = 60
    d.dof.use_dof = True; d.dof.aperture_blades = 7; o.rotation_mode = 'QUATERNION'; R['cam'] = o
    return o

def aim(o, loc, target, lens, fstop, focus=None, roll=0):
    from mathutils import Vector, Quaternion
    loc, target = Vector(loc), Vector(target); o.location = loc
    o.rotation_quaternion = (target - loc).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), D(roll))
    o.data.lens = lens; o.data.dof.aperture_fstop = fstop; o.data.dof.focus_distance = focus if focus else (target - loc).length

def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); R = build(); lights(R); camera(R); setup(); return R
