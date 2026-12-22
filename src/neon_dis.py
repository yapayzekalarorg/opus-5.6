"""Blender: tabeladaki dört duruşun köşe konumlarını dışa aktarır -> cache/neon_durus.npz"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *; from filiz import *
bpy.ops.wm.read_factory_settings(use_empty=True); f = Filiz().govde()
D_ = [dict(kemik=dict(omuz_sol=(0, 0, -.15), biyik_sol=(0, 0, .04), biyik_sag=(0, 0, -.04)), kol_sol=((-118, 262, 120), (-1, .1, -.4), 1.)), dict(selam=1, salla=.2, kemik=dict(biyik_sol=(0, 0, -.30), biyik_sag=(0, 0, .30), yaprak_sol=(0, 0, .16), yaprak_sag=(0, 0, .16)), egz=.05, kol_sag=((118, 262, 120), (1, .1, -.4), 1.)),
      dict(ez=1.07, egz=.13, kemik=dict(omuz_sol=(0, 0, -.75), omuz_sag=(0, 0, .75), biyik_sol=(0, 0, -.42), biyik_sag=(0, 0, .42), yaprak_sol=(0, 0, .34), yaprak_sag=(0, 0, .30))), dict(ez=.84, egz=-.10, kemik=dict(omuz_sol=(0, 0, -1.7), omuz_sag=(0, 0, 1.7), biyik_sol=(0, 0, -.65), biyik_sag=(0, 0, .65), yaprak_sol=(0, 0, -.45), yaprak_sag=(0, 0, -.55), yaprak_sol_uc=(0, 0, -.4), yaprak_sag_uc=(0, 0, -.35)))]
O = {}
for i, p in enumerate(D_):
    f.koy(i + 1, p=p); bpy.context.scene.frame_set(i + 1); dg = bpy.context.evaluated_depsgraph_get()
    for ad, o in (('g', f.g), ('b', f.b)): e = o.evaluated_get(dg); n = len(e.data.vertices); c = np.empty(n * 3, np.float32); e.data.vertices.foreach_get('co', c); M = np.array(e.matrix_world); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; O[f'{ad}{i}'] = np.stack([c[:, 0], c[:, 2]], 1)
np.savez(os.path.join(KOK, 'cache', 'neon_durus.npz'), **O); print('>> tamam')
