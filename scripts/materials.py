"""Cycles materials. Kept light (glossy/diffuse closures, image textures) so the film renders on a small CPU."""
import bpy, os
import meshkit
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures')

class NT:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); meshkit.MATS[name] = s.m
        s.uv = None
    def n(s, kind, inp=None, **kw):
        x = s.t.nodes.new('ShaderNode' + kind)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (inp or {}).items():
            if hasattr(v, 'is_output'): s.t.links.new(v, x.inputs[k])
            else: x.inputs[k].default_value = v
        return x
    def tex(s, img, scale, sy=None, col=False):
        if s.uv is None: s.uv = s.n('UVMap', uv_map='UV').outputs[0]
        mp = s.n('Mapping', {'Vector': s.uv, 'Scale': (scale, sy or scale, 1)})
        im = bpy.data.images.get(img + '.png') or bpy.data.images.load(os.path.join(TEX, img + '.png'))
        im.colorspace_settings.name = 'Non-Color'
        return s.n('TexImage', {'Vector': mp.outputs[0]}, image=im).outputs[0]
    def rng(s, v, a, b, c, d): return s.n('MapRange', {0: v, 1: a, 2: b, 3: c, 4: d}).outputs[0]
    def mix(s, f, a, b): return s.n('MixRGB', {0: f, 1: a, 2: b}).outputs[0]
    def mul(s, a, b): return s.n('Math', {0: a, 1: b}, operation='MULTIPLY').outputs[0]
    def add(s, a, b): return s.n('Math', {0: a, 1: b}, operation='ADD').outputs[0]
    def bump(s, h, dist, st=1.0): return s.n('Bump', {'Height': h, 'Distance': dist, 'Strength': st}).outputs[0]
    def mixsh(s, f, a, b): return s.n('MixShader', {0: f, 1: a, 2: b}).outputs[0]
    def out(s, sh): s.t.links.new(sh, s.n('OutputMaterial').outputs[0] if False else s.n('OutputMaterial').inputs[0]); return s.m

def metal(name, hi, lo, r0, r1, detail, dscale, ddist, dirt=.10):
    m = NT(name); pat = m.tex('patina', .55); br = m.tex('brushed', 1.4); de = m.tex(detail, dscale)
    col = m.mix(m.rng(pat, .30, .72, 0, 1), (*lo, 1), (*hi, 1))
    if detail == 'retic': col = m.mix(m.rng(de, 0, .7, 1, 0), col, (lo[0] * .10, lo[1] * .09, lo[2] * .08, 1))
    if detail == 'chased': col = m.mix(m.rng(de, 0, .9, .45, 0), col, (lo[0] * .25, lo[1] * .22, lo[2] * .18, 1))
    ro = m.add(m.rng(br, .2, .8, r0, r1), m.rng(pat, .25, .6, dirt, 0))
    nrm = m.bump(m.add(de, m.mul(br, .10)), ddist)
    g = m.n('BsdfAnisotropic', {'Color': col, 'Roughness': ro, 'Normal': nrm}, distribution='GGX')
    return m.out(g.outputs[0])

def lacquered(name, c0, c1, grain=(1.6, 1.6), gloss=.16, flake=None):
    """grain-figured wood under a clear coat"""
    m = NT(name); w = m.tex('wood', *grain); p = m.tex('patina', .8)
    col = m.mix(m.rng(w, .10, .72, 0, 1), (*c0, 1), (*c1, 1))
    nrm = m.bump(w, .0012)
    dif = m.n('BsdfDiffuse', {'Color': col, 'Normal': nrm}).outputs[0]
    gl = m.n('BsdfAnisotropic', {'Color': (.9, .9, .9, 1), 'Roughness': m.rng(p, .3, .7, gloss + .16, gloss), 'Normal': nrm}, distribution='GGX').outputs[0]
    fr = m.n('Fresnel', {'IOR': 1.5}).outputs[0]
    return m.out(m.mixsh(fr, dif, gl))

def make():
    metal('gold', (.90, .60, .235), (.60, .33, .10), .16, .32, 'retic', 3.1, .0011)
    metal('goldfine', (.92, .63, .26), (.66, .38, .13), .14, .30, 'hammer', 3.0, .0012)
    metal('goldface', (.88, .60, .25), (.74, .46, .17), .24, .30, 'patina', 1.0, .0010, .04)
    metal('goldrope', (.86, .56, .20), (.52, .28, .08), .20, .36, 'rope', 1.0, .0060)
    metal('floorgold', (.50, .32, .105), (.24, .135, .04), .26, .44, 'retic', 1.3, .0020)
    metal('silver', (.82, .84, .88), (.50, .51, .54), .16, .34, 'retic', 4.3, .0011)
    metal('silverh', (.80, .82, .86), (.46, .47, .50), .16, .32, 'hammer', 2.6, .0030)
    metal('bronze', (.115, .080, .050), (.040, .030, .022), .30, .50, 'chased', 2.2, .0040, .15)
    metal('chased', (.80, .52, .19), (.50, .28, .09), .20, .36, 'chased', 2.6, .0045)
    lacquered('lacquer', (.022, .001, .001), (.215, .0055, .0045), (1.5, 2.2), .13)
    lacquered('enamel', (.002, .003, .018), (.007, .022, .150), (1.5, 2.2), .11)
    lacquered('wood', (.002, .0014, .001), (.026, .012, .007), (1.1, 1.6), .20)
    for k, c in dict(w=(.105, .092, .076), y=(.095, .046, .008), r=(.085, .006, .004), g=(.005, .027, .016), b=(.005, .010, .048)).items():
        m = NT('sand' + k); s = m.tex('sand', 1.6)
        m.out(m.n('BsdfDiffuse', {'Color': m.mix(m.rng(s, .3, .7, .55, 0), (*c, 1), (c[0] * .25, c[1] * .25, c[2] * .25, 1)), 'Normal': m.bump(s, .008)}).outputs[0])
    # polished black floor
    m = NT('floor'); p = m.tex('patina', .16); b = m.tex('brushed', .5)
    far = m.n('VectorMath', {0: m.n('TexCoord').outputs['Object']}, operation='LENGTH').outputs['Value']; fd = m.rng(far, 2.6, 6.6, .85, 0)
    gl = m.n('BsdfAnisotropic', {'Color': m.n('CombineColor', {0: fd, 1: fd, 2: fd}).outputs[0], 'Roughness': m.add(m.rng(p, .3, .7, .05, .17), m.mul(b, .05)), 'Normal': m.bump(b, .0008)}, distribution='GGX').outputs[0]
    m.out(m.mixsh(m.n('Fresnel', {'IOR': 1.62}).outputs[0], m.n('BsdfDiffuse', {'Color': (.004, .0035, .003, 1)}).outputs[0], gl))
    # radially brushed disc: the conic highlight that the reference cubes carry
    m = NT('radial'); br = m.tex('brushed', .7); tan = m.n('Tangent', direction_type='RADIAL', axis='Z').outputs[0]
    m.out(m.n('BsdfAnisotropic', {'Color': (.90, .60, .24, 1), 'Roughness': m.rng(br, .2, .8, .24, .36), 'Anisotropy': .82, 'Tangent': tan}, distribution='GGX').outputs[0])
    # crystal for the Urim and Thummim lenses
    m = NT('crystal'); f = m.n('Fresnel', {'IOR': 1.6}).outputs[0]
    m.out(m.mixsh(f, m.n('BsdfTransparent', {'Color': (.72, .84, .95, 1)}).outputs[0], m.n('BsdfAnisotropic', {'Color': (1, 1, 1, 1), 'Roughness': .03}, distribution='GGX').outputs[0]))
    # seer stone: banded brown egg that turns to clear light with a five-colour thigle rim
    m = NT('stone'); glow = m.n('Value', name='GLOW', label='GLOW'); w = m.tex('wood', .8, 2.2)
    face = m.n('LayerWeight', {'Blend': .5}).outputs['Facing']
    ramp = m.n('ValToRGB', {0: face}); cr = ramp.color_ramp; cr.interpolation = 'EASE'
    for e, (p_, c) in zip([cr.elements[0], cr.elements[1]] + [cr.elements.new(.5) for _ in range(5)], ((0, (1, .97, .90, 1)), (1, (.10, .16, 1, 1)), (.42, (1, .95, .80, 1)), (.60, (1, .72, .16, 1)), (.72, (1, .14, .05, 1)), (.83, (.10, .9, .28, 1)), (.91, (.10, .45, 1, 1)))):
        e.position = p_; e.color = c
    col = m.mix(m.rng(w, .2, .7, 0, 1), (.035, .014, .006, 1), (.22, .095, .035, 1))
    base = m.mixsh(m.n('Fresnel', {'IOR': 1.55}).outputs[0], m.n('BsdfDiffuse', {'Color': col}).outputs[0], m.n('BsdfAnisotropic', {'Color': (1, 1, 1, 1), 'Roughness': .28}, distribution='GGX').outputs[0])
    m.out(m.n('AddShader', {0: base, 1: m.n('Emission', {'Color': ramp.outputs[0], 'Strength': glow.outputs[0]}).outputs[0]}).outputs[0])
    # ember behind the iris
    m = NT('ember'); em = m.n('Value', name='EMBER', label='EMBER')
    m.out(m.n('Emission', {'Color': (1, .55, .18, 1), 'Strength': em.outputs[0]}).outputs[0])
    # sheets of light escaping through the slits of the opened inner cube
    m = NT('rays'); ray = m.n('Value', name='RAYS', label='RAYS')
    geo = m.n('TexCoord').outputs['Object']; sep = m.n('SeparateXYZ', {0: geo})
    rad = m.n('VectorMath', {0: geo}, operation='LENGTH').outputs['Value']
    ang = m.n('Math', {0: sep.outputs[1], 1: sep.outputs[0]}, operation='ARCTAN2').outputs[0]
    nz = m.n('TexNoise', {'Scale': 7.0, 'Detail': 2.0, 'W': ang}, noise_dimensions='1D').outputs[0]
    fall = m.n('Math', {0: m.rng(rad, .16, 1.3, 1, 0), 1: 4.5}, operation='POWER').outputs[0]
    st = m.mul(m.mul(fall, m.rng(nz, .44, .70, .03, 1)), ray.outputs[0])
    m.out(m.n('AddShader', {0: m.n('BsdfTransparent').outputs[0], 1: m.n('Emission', {'Color': (1, .66, .30, 1), 'Strength': st}).outputs[0]}).outputs[0])
