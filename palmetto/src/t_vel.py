"""Hiz ozniteligiyle bulaniklik, anahtar kareli hareketle ayni uzunlukta mi? (iz genisligi piksel olarak olculur)"""
import bpy, numpy as np, sys
from common import *
s, o = reset((640, 120), 99, 256, look=None, view='Raw'); o.data.type = 'ORTHO'; o.data.ortho_scale = 6.4; look(o, (0, 0, 10), (0, 0, 0), (0, 1, 0)); s.cycles.use_denoising = False; s.render.motion_blur_shutter = .5
m = bpy.data.materials.new('e'); m.use_nodes = True; N = m.node_tree; N.nodes.clear(); e = N.nodes.new('ShaderNodeEmission'); q = N.nodes.new('ShaderNodeOutputMaterial'); N.links.new(e.outputs[0], q.inputs[0])
def run(tag, vel, objmove, cammove, V=30.):
    for x in [x for x in bpy.data.objects if x.type == 'MESH']: bpy.data.objects.remove(x)
    a = mesh('p', [(-.05, -.3, 0), (.05, -.3, 0), (.05, .3, 0), (-.05, .3, 0)], [(0, 1, 2, 3)], m); o.animation_data_clear(); o.location = (0, 0, 10)
    if vel: a.data.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.tile([V, 0, 0], 4).astype(np.float32))
    for f in (4, 5, 6):
        if objmove: a.location.x = f - 5; a.keyframe_insert('location', frame=f)
        if cammove: o.location.x = f - 5; o.keyframe_insert('location', frame=f)
    s.render.use_motion_blur = True; s.frame_set(5); a.data.update(); fn = sys.argv[1] + f'/v_{tag}.png'; render(fn)
    im = bpy.data.images.load(fn); w, h = im.size; p = np.array(im.pixels[:]).reshape(h, w, 4)[h // 2, :, 0]; k = np.where(p > .06)[0]; print(tag, 'iz', (k[0], k[-1], len(k)) if len(k) else None, 'tepe', round(float(p.max()), 3), 'px/birim', w / 6.4)
s.render.dither_intensity = 0
run('hiz30', 1, 0, 0); run('anahtar', 0, 1, 0); run('hiz30+kamera', 1, 0, 1); run('anahtar+kamera', 0, 1, 1)
for V in (24., 36., 40.): run(f'hiz{V:.0f}', 1, 0, 0, V); run(f'hiz{V:.0f}+kamera', 1, 0, 1, V)
