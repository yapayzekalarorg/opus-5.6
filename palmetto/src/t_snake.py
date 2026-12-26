import sys, time, numpy as np, bpy
from common import *; from snake import *; import mats
out = sys.argv[1]; shots = sys.argv[2].split(','); pct = int(sys.argv[3]) if len(sys.argv) > 3 else 60
t = time.time(); s, cam = reset(pct=pct, spp=48)
sn = Snake(lod=2); mats.realistic(sn); print('kurulum', round(time.time() - t, 1), 'vert', sum(len(o.data.vertices) for o in sn.objs))
# kivrimli yol
u = np.linspace(0, 1, 40); P = np.stack([u * 13 - 6, .9 * np.sin(u * 13), 0 * u], 1); pa = Path(spline(P))
fr = frames(pa, pa.len - .6, pitch=.0); sn.set_tongue(1., .25); sn.pose(fr)
m, g = material('fl'); g.out(g.principled(Base_Color=(.035, .04, .04), Roughness=.5)); mesh('f', [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], m)
w, g = world(s) if False else (None, None)
from nodes import world as W
w, g = W(s); g.out(g.node('ShaderNodeBackground', {'Color': (.35, .42, .5), 'Strength': .25}), kind='ShaderNodeOutputWorld')
hp = at(fr, .18); hd = unit(at(fr, 0) - at(fr, .3)); lf = np.cross([0, 0, 1], hd)
light('AREA', hp + lf * 1.2 + [0, 0, 2.2], hp, 90, 1.2, (1, .95, .88)); light('AREA', hp - lf * 2 - hd * 1.5 + [0, 0, 1.0], hp, 60, .8, (.75, .88, 1))
cam.data.lens = 70; cam.data.dof.use_dof = False
V = dict(side=(hp + lf * 1.15 + hd * .25 + [0, 0, .12], hp - hd * .05), top=(hp + hd * .25 + [0, 0, 1.5], hp - hd * .1), q34=(hp + hd * .8 + lf * .62 + [0, 0, .38], hp - hd * .06),
         mid=(np.array([1.0, -4.5, 6.5]), np.array([1.6, 0, 0])), scal=None)
b = at(fr, 3.2); V['scal'] = (b + np.array([.1, -.35, 1.0]), b)
for k in shots:
    p, q = V[k]; look(cam, p, q, up=hd if k == 'top' else (0, 0, 1)); print(k, round(render(f'{out}/s_{k}.png'), 1))
