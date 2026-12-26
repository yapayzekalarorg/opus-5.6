"""Shader dugumlerini duz matematik gibi yazmak icin kucuk yardimci."""
import bpy

class V:
    def __init__(s, nt, sock): s.nt, s.o = nt, sock
    def _m(s, op, *a, **k): return math(s.nt, op, s, *a, **k)
    def __add__(s, b): return s._m('ADD', b)
    __radd__ = __add__
    def __sub__(s, b): return s._m('SUBTRACT', b)
    def __rsub__(s, b): return math(s.nt, 'SUBTRACT', b, s)
    def __mul__(s, b): return s._m('MULTIPLY', b)
    __rmul__ = __mul__
    def __truediv__(s, b): return s._m('DIVIDE', b)
    def __rtruediv__(s, b): return math(s.nt, 'DIVIDE', b, s)
    def __pow__(s, b): return s._m('POWER', b)
    def __neg__(s): return s._m('MULTIPLY', -1.0)
    def abs(s): return s._m('ABSOLUTE')
    def sin(s): return s._m('SINE')
    def exp(s): return s._m('EXPONENT')
    def cos(s): return s._m('COSINE')
    def sqrt(s): return s._m('SQRT')
    def fract(s): return s._m('FRACT')
    def floor(s): return s._m('FLOOR')
    def gt(s, b): return s._m('GREATER_THAN', b)
    def lt(s, b): return s._m('LESS_THAN', b)
    def min(s, b): return s._m('MINIMUM', b)
    def max(s, b): return s._m('MAXIMUM', b)
    def clamp(s): return math(s.nt, 'ADD', s, 0.0, clamp=True)
    def ss(s, a, b):  # smoothstep
        n = s.nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'
        put(s.nt, n.inputs[0], s); put(s.nt, n.inputs[1], a); put(s.nt, n.inputs[2], b)
        n.inputs[3].default_value = 0; n.inputs[4].default_value = 1
        return V(s.nt, n.outputs[0])
    def xyz(s):
        n = s.nt.nodes.new('ShaderNodeSeparateXYZ'); put(s.nt, n.inputs[0], s)
        return [V(s.nt, o) for o in n.outputs]

def put(nt, inp, v):
    if v is None: return
    if isinstance(v, V): nt.links.new(v.o, inp)
    elif isinstance(v, bpy.types.NodeSocket): nt.links.new(v, inp)
    else:
        if isinstance(v, (tuple, list)):
            dv = inp.default_value
            if hasattr(dv, '__len__'):
                v = list(v)
                if len(dv) == 4 and len(v) == 3: v = v + [1.0]
        elif hasattr(inp.default_value, '__len__'):
            n = len(inp.default_value); v = [v] * n
            if n == 4: v[3] = 1.0
        inp.default_value = v

def math(nt, op, *a, clamp=False):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate(a): put(nt, n.inputs[i], x)
    return V(nt, n.outputs[0])

class G:
    """Bir malzeme/dunya agaci."""
    def __init__(s, nt): s.nt = nt
    def node(s, t, ins=None, out=0, **props):
        n = s.nt.nodes.new(t)
        for k, v in props.items(): setattr(n, k, v)
        for k, v in (ins or {}).items(): put(s.nt, n.inputs[k], v)
        return V(s.nt, n.outputs[out])
    def raw(s, t, ins=None, **props):
        n = s.nt.nodes.new(t)
        for k, v in props.items(): setattr(n, k, v)
        for k, v in (ins or {}).items(): put(s.nt, n.inputs[k], v)
        return n
    def attr(s, name, out='Vector'):
        n = s.nt.nodes.new('ShaderNodeAttribute'); n.attribute_name = name
        return V(s.nt, n.outputs[out])
    def coord(s, out='Object'): return s.node('ShaderNodeTexCoord', out=out)
    def pos(s): return s.node('ShaderNodeNewGeometry', out='Position')
    def normal(s): return s.node('ShaderNodeNewGeometry', out='Normal')
    def val(s, v, name=None):
        n = s.nt.nodes.new('ShaderNodeValue'); n.outputs[0].default_value = v
        if name: n.name = name; n.label = name
        return V(s.nt, n.outputs[0])
    def noise(s, vec, scale=5., detail=3., rough=.5, dist=0., w=None, out=0):
        n = s.nt.nodes.new('ShaderNodeTexNoise')
        if w is not None: n.noise_dimensions = '4D'; put(s.nt, n.inputs['W'], w)
        for k, v in (('Vector', vec), ('Scale', scale), ('Detail', detail), ('Roughness', rough), ('Distortion', dist)): put(s.nt, n.inputs[k], v)
        return V(s.nt, n.outputs[out])
    def voronoi(s, vec, scale=5., feature='F1', out='Distance', rnd=1., dim='3D'):
        n = s.nt.nodes.new('ShaderNodeTexVoronoi'); n.voronoi_dimensions = dim; n.feature = feature
        put(s.nt, n.inputs['Vector'], vec); put(s.nt, n.inputs['Scale'], scale); put(s.nt, n.inputs['Randomness'], rnd)
        return V(s.nt, n.outputs[out])
    def mix(s, a, b, f, blend='MIX', clamp=True):
        n = s.nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = blend; n.clamp_factor = clamp
        put(s.nt, n.inputs[0], f); put(s.nt, n.inputs[6], a); put(s.nt, n.inputs[7], b)
        return V(s.nt, n.outputs[2])
    def ramp(s, f, stops, interp='LINEAR'):
        n = s.nt.nodes.new('ShaderNodeValToRGB'); r = n.color_ramp; r.interpolation = interp
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops):
            e.position = p; e.color = (*c, 1) if len(c) == 3 else c
        put(s.nt, n.inputs[0], f); return V(s.nt, n.outputs[0])
    def vec(s, x, y, z):
        n = s.nt.nodes.new('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)): put(s.nt, n.inputs[i], v)
        return V(s.nt, n.outputs[0])
    def vmath(s, op, *a, out=0):
        n = s.nt.nodes.new('ShaderNodeVectorMath'); n.operation = op
        for i, x in enumerate(a): put(s.nt, n.inputs[i], x)
        return V(s.nt, n.outputs[out])
    def scale(s, v, k):
        n = s.nt.nodes.new('ShaderNodeVectorMath'); n.operation = 'SCALE'
        put(s.nt, n.inputs[0], v); put(s.nt, n.inputs['Scale'], k); return V(s.nt, n.outputs[0])
    def dot(s, a, b): return s.vmath('DOT_PRODUCT', a, b, out='Value')
    def length(s, a): return s.vmath('LENGTH', a, out='Value')
    def fresnel(s, ior=1.45): return s.node('ShaderNodeFresnel', {'IOR': ior})
    def facing(s, blend=.5): return s.node('ShaderNodeLayerWeight', {'Blend': blend}, out='Facing')
    def bump(s, h, strength=.3, dist=.01, normal=None):
        return s.node('ShaderNodeBump', {'Height': h, 'Strength': strength, 'Distance': dist, 'Normal': normal})
    def principled(s, **k):
        ins = {a.replace('_', ' '): b for a, b in k.items()}
        return s.node('ShaderNodeBsdfPrincipled', ins)
    def emit(s, col, strength=1.): return s.node('ShaderNodeEmission', {'Color': col, 'Strength': strength})
    def mixsh(s, a, b, f):
        n = s.nt.nodes.new('ShaderNodeMixShader'); put(s.nt, n.inputs[0], f); put(s.nt, n.inputs[1], a); put(s.nt, n.inputs[2], b)
        return V(s.nt, n.outputs[0])
    def addsh(s, a, b):
        n = s.nt.nodes.new('ShaderNodeAddShader'); put(s.nt, n.inputs[0], a); put(s.nt, n.inputs[1], b)
        return V(s.nt, n.outputs[0])
    def transp(s, col=(1, 1, 1)): return s.node('ShaderNodeBsdfTransparent', {'Color': col})
    def out(s, surf=None, vol=None, disp=None, kind='ShaderNodeOutputMaterial'):
        n = s.nt.nodes.new(kind)
        put(s.nt, n.inputs[0], surf)
        if vol is not None: put(s.nt, n.inputs['Volume'], vol)
        if disp is not None: put(s.nt, n.inputs['Displacement'], disp)
        return n

def material(name):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    m.node_tree.nodes.clear()
    return m, G(m.node_tree)

def world(scene):
    w = bpy.data.worlds.new('W'); scene.world = w
    try: w.use_nodes = True
    except Exception: pass
    w.node_tree.nodes.clear()
    return w, G(w.node_tree)
