"""Evren sürücüsü: blender -b -P evren.py -- <evren> <kareler> <yüzde> <örnek> <çıktı klasörü>
Kareler '0-119/10' ya da '5,9' biçiminde. Var olan kare atlanır; cache/BEKLE ve cache/DUR dosyalarına uyar."""
import sys, os, json, time, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from ortak import *; from filiz import *; import kurgu as K; import cel
from mathutils import Vector, Quaternion
bl = lambda p: Vector((p[0], -p[2], p[1]))                       # y yukarı -> z yukarı
class Evren:
    ad = ''; ornek = 48; yay = None; perde = .5; kesik = ()
    def __init__(s, pct, spp): s.sahne, s.cam = kur(pct=pct, spp=spp or s.ornek, **s.ayar()); s.pct = pct; s.kur()
    def ayar(s): return {}
    def kamera(s, k): return K.kamera(k)
    def kam_koy(s, k, fr):
        p, h, ln, f, ap = s.kamera(k); look(s.cam, bl(p), bl(h), (0, 1. - float(K.us(364, 392, k)), 1) if 355 < k < 392 else (0, 0, 1)); c = s.cam.data; q = s.cam.matrix_world.to_quaternion(); s.cam.location = bl(p)
        if getattr(s, '_cq', None) and s._cq.dot(q) < 0: q = -q
        s._cq = q.copy(); s.cam.rotation_quaternion = q; c.lens = ln; c.dof.use_dof = ap > 0; c.dof.focus_distance = f; c.dof.aperture_fstop = ln / 1000 / (2 * max(ap, 1e-5)); c.dof.aperture_blades = 0
        for a in ('location', 'rotation_quaternion'): s.cam.keyframe_insert(a, frame=fr)
        for a in ('lens', 'dof.focus_distance', 'dof.aperture_fstop'): c.keyframe_insert(a, frame=fr)
    def filiz_koy(s, f, k):
        x, y, z, ry = K.yol(k); f.koy(k, x, y, z, ry, K.poz_(k), s.yay(k / 30) if s.yay else None)
    def kur(s): pass
    def anahtar(s, ks): pass                                     # kare aralığı için anahtarlar
    def kare(s, k): pass                                         # tek kare güncellemesi (frame_set'ten sonra)
    def sikistir(s, g, fn):
        """Çok parçalı EXR'ı (12 MB) altı kanallı tek parçaya (3 MB) indirir"""
        import OpenImageIO as o
        C = {}; i = o.ImageInput.open(g); n = 0
        while i.seek_subimage(n, 0): q = i.spec(); a = i.read_image(n, 0, 0, q.nchannels, 'float').reshape(q.height, q.width, -1); [C.__setitem__(c, a[..., j]) for j, c in enumerate(q.channelnames)]; n += 1
        i.close(); b = lambda e: next(v for k, v in C.items() if k.endswith(e) and 'Noisy' not in k); A = np.stack([b('Combined.R'), b('Combined.G'), b('Combined.B'), np.minimum(b('Depth.Z'), 200), b('filiz.X'), b('parilti.X')], -1).astype(np.float32); q = o.ImageSpec(A.shape[1], A.shape[0], 6, 'half'); q.channelnames = ('R', 'G', 'B', 'Depth.Z', 'filiz.V', 'parilti.V'); q['compression'] = 'dwaa:45'; t = fn[:-4] + '_kucuk.exr'; w = o.ImageOutput.create(t); ok = w.open(t, q) and w.write_image(A); w.close()
        if not ok: raise RuntimeError('EXR yazilamadi ' + w.geterror())
        os.remove(g); os.replace(t, fn)
    def dogrula(s):
        for o in bpy.data.objects:
            for I in (o, o.data):
                if I and getattr(I, 'animation_data', None): dogrusal(I)
        for m in bpy.data.materials:
            if m.node_tree and m.node_tree.animation_data: dogrusal(m.node_tree, sabit=False)
    def deger(s, mat, ad, v, k, sabit=False):
        """Malzemedeki adlı Value düğümünü anahtarla"""
        n = mat.node_tree.nodes.get(ad)
        if n is None: return
        n.outputs[0].default_value = v; n.outputs[0].keyframe_insert('default_value', frame=k)
    def calis(s, ks, out):
        os.makedirs(out, exist_ok=True); hep = sorted({q for k in ks for q in (k - 1, k, k + 1)}); T = time.time(); s.hep = hep
        for q in hep: s.kam_koy(q, q); s.anahtar(q)
        s.dogrula(); kt = os.environ.get('KONTROL')
        for k in ks:
            fn = f'{out}/{k + (1000 if k < 0 else 0):04d}.exr'
            if os.path.exists(fn) and 'dene' not in out: continue
            while kt and os.path.exists(kt + '/BEKLE') and not os.path.exists(kt + '/DUR'): time.sleep(2)
            if kt and os.path.exists(kt + '/DUR'): print('DUR'); break
            s.sahne.frame_set(k); bpy.context.view_layer.update(); s.k = k; s.kare(k); g = fn[:-4] + '_gecici.exr'; dt = cek(g); s.sikistir(g, fn); c = s.cam; M = c.matrix_world
            json.dump(dict(M=[list(r) for r in M], lens=c.data.lens), open(fn[:-4] + '.json', 'w')); print(f'SURE {s.ad} {k} {dt:.1f}s', flush=True)
        print(f'>> BITTI {time.time() - T:.0f}s', flush=True)
def ayikla(a):
    L = []
    for q in a.split(','):
        if '-' in q[1:]: b = q.split('/'); x, y = map(int, b[0].split('-')) if b[0][0] != '-' else (-int(b[0].split('-')[1]), -int(b[0].split('-')[2])); L += list(range(x, y + 1, int(b[1]) if len(b) > 1 else 1))
        else: L.append(int(q))
    return L
if __name__ == '__main__':
    sys.modules['evren'] = sys.modules['__main__']; a = sys.argv[sys.argv.index('--') + 1:]; t0 = time.time(); m = importlib.import_module('e_' + a[0]); e = m.Bu(int(a[2]), int(a[3])); print(f'>> kuruldu {time.time() - t0:.0f}s', flush=True); e.calis(ayikla(a[1]), a[4] if len(a) > 4 else os.path.join(KOK, 'cache', 'dene', a[0]))
