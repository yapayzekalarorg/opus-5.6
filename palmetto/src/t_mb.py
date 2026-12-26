import sys, time, numpy as np, bpy
from common import *; from snake import *; import mats
from nodes import world as W
out = sys.argv[1]; s, cam = reset(pct=40, spp=32)
sn = Snake(lod=0); mats.realistic(sn); print('vert', sum(len(o.data.vertices) for o in sn.objs))
P = np.stack([np.linspace(-6, 7, 40), .9 * np.sin(np.linspace(0, 13, 40)), 0 * np.linspace(0, 1, 40)], 1); pa = Path(spline(P))
w, g = W(s); g.out(g.node('ShaderNodeBackground', {'Color': (.5, .5, .5), 'Strength': 1.}), kind='ShaderNodeOutputWorld')
f0, f1 = frames(pa, pa.len - 1.0), frames(pa, pa.len - .7); look(cam, (3.5, -3, 3.5), (4, 0, 0))
s.render.use_motion_blur = True; s.render.motion_blur_shutter = .5
t = time.time(); sn.pose(f0, f1); print('pose', round(time.time() - t, 2))
print(round(render(out + '/mb1.png'), 1))
# maske: gecis pulunun ayri nesnesi + AOV
vl = s.view_layers[0]; a = vl.aovs.add(); a.name = 'portal'; a.type = 'VALUE'
print('aov', [x.name for x in vl.aovs], 'imgset', [e.identifier for e in s.render.image_settings.bl_rna.properties['file_format'].enum_items])
print('compnt', s.compositing_node_group, s.render.use_compositing)
ng = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); s.compositing_node_group = ng
rl = ng.nodes.new('CompositorNodeRLayers'); fo = ng.nodes.new('CompositorNodeOutputFile'); print('RL out', [o.name for o in rl.outputs]); print('FO', [p.identifier for p in fo.bl_rna.properties], [i.name for i in fo.inputs])
