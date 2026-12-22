"""Onaylı görünüm: filiz3d.js gölgelendiricisinin Cycles karşılığı (kendinden renkli çizgi film gölgesi, kontur, kayan parlamalar)."""
import bpy, numpy as np, os
from mathutils import Vector
from nodes import *
from filiz import *
def srgb(c): c = np.asarray(c, float); return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4))
def resim(ad, veri=True):
    im = bpy.data.images.get(ad) or bpy.data.images.load(os.path.join(VERI, ad)); im.colorspace_settings.name = 'Non-Color' if veri else 'sRGB'; return im
def dogru(g, c): return g.node('ShaderNodeGamma', {0: c, 1: 2.2})
def yuz_maske(g, o, yuz=None):
    """İfade atlasından mürekkep maskesi. 'yuz' değeri nesne özelliğiyle değil, Value düğümüyle anahtarlanır."""
    x, y, z = o.xyz(); pz = 2000. / (2000. - z); X = x * pz + 590.; Y = 627. - (y - 535.) * pz; u = (X - 470.) / 270.; v = (Y - 580.) / 270.
    n = g.val(0, 'yuz') if yuz is None else yuz; sx = n - (n / 4.).floor() * 4.; sy = (n / 4.).floor(); ic = u.gt(.01) * u.lt(.99) * v.gt(.01) * v.lt(.99) * z.gt(0.)
    t = g.raw('ShaderNodeTexImage', {0: g.vec((sx + u) / 4., 1. - (sy + v) / 4., 0)}, interpolation='Cubic', extension='CLIP', image=resim('yuz.png')); r = g.node('ShaderNodeSeparateColor', {0: V(g.nt, t.outputs[0])}, out=0); return r * ic * y.lt(640.), X, Y, z
def yaprak_maske(g, X, Y):
    t = g.raw('ShaderNodeTexImage', {0: g.vec(X / 1254., 1. - Y / 1254., 0)}, interpolation='Cubic', extension='EXTEND', image=resim('yaprak.png')); n = g.raw('ShaderNodeSeparateColor', {0: V(g.nt, t.outputs[0])}); return [V(g.nt, n.outputs[i]) for i in range(3)]
def taban(g):
    """Ortak maskeler: her evrenin malzemesi bunları kullanır. Dönüş sözlüğü V değerleri."""
    o = g.attr('o'); mu, X, Y, z = yuz_maske(g, o); da, tu, go = yaprak_maske(g, X, Y); x, y, _ = o.xyz(); yap = y.gt(622.); on = z.ss(20., 85.); on2 = z.ss(0., 12.)
    ax = x.abs(); bl = (ax - 214.) * .419 + (y - 243.) * -.908; eld = bl.ss(-.6, .6) * ax.gt(165.) * y.gt(120.) * y.lt(262.)
    E = g.length(g.vmath('DIVIDE', g.vmath('SUBTRACT', o, (0, 332, 0)), (175, 173, 168))); bac = (E - 1.014).ss(-.003, .003) * (y - 141. + (x * .09).sin() * 4.).ss(-.6, .6) * y.lt(185.) * ax.lt(120.)
    return dict(o=o, x=x, y=y, z=z, murekkep=mu, damar=da * yap, turkuaz=tu * yap, golge=go * (1. - yap) * on, yaprak=yap, eldiven=eld, bacak=bac, K=g.attr('K', 'Fac'))
def cizgi_isik(g):
    n = g.node('ShaderNodeVectorTransform', {0: g.normal()}, vector_type='NORMAL', convert_from='WORLD', convert_to='CAMERA'); x, y, z = n.xyz(); return x * -.4214 + y * .3813 + z * .8228, y, z
def aov(g, ad, v): n = g.nt.nodes.new('ShaderNodeOutputAOV'); n.aov_name = ad; put(g.nt, n.inputs['Value'], v)
def cel_malzeme(ic=1., canli=0., dag=0.):
    """ic: kendi rengi (yayım) payı; canli: sahne ışığından alınan cila payı"""
    m, g = material('cel'); T = taban(g); I, ny, nz = cizgi_isik(g); yap = T['yaprak']; c = g.mix((40/255., 221/255., 156/255.), (33/255., 218/255., 154/255.), yap); c = g.mix(c, (0, 226/255., 209/255.), T['turkuaz']); c = g.mix(c, (28/255., 196/255., 133/255.), T['golge']); c = g.mix(c, (214/255., 1, 222/255.), T['damar']); c = g.mix(c, (0, .886, .82), T['eldiven'])
    c = g.mix(c, g.mix(c, (.55, .91, .86), 1., 'MULTIPLY'), T['bacak']); ks = yap * I.ss(-.55, .35) + (1. - yap) * I.ss(-.02, .10); k = (1. - ks) * (yap * -.16 + (1. - yap) * -.20) + 1.; k = k * (1. + (I - .7) * .07 + ny * .05); k = k * (1. - T['damar'] * .9) + T['damar'] * .9
    b = g.scale(c, k); b = g.mix(b, (.92, .98, .95), (g.attr('pd', 'Fac') * -1.).ss(-.6, .6) * .96 * nz.gt(.05)); b = g.mix(b, (7/255., 14/255., 11/255.), T['murekkep']); aov(g, 'filiz', 1.)
    s = g.emit(dogru(g, b), ic)
    if dag: s = g.addsh(s, g.node('ShaderNodeBsdfDiffuse', {'Color': g.scale(dogru(g, b), dag)}))
    if canli: s = g.addsh(s, g.node('ShaderNodeBsdfGlossy', {'Color': (canli,) * 3, 'Roughness': .12}))
    g.out(s); mb, g = material('cel_biyik'); I, ny, nz = cizgi_isik(g); b = g.mix((.022, .034, .030), (.075, .092, .086), I.ss(.1, 1.)); b = g.mix(b, (.83, .84, .85), (g.attr('pd', 'Fac') * -1.).ss(-.6, .6) * .95); aov(g, 'filiz', 1.); s = g.emit(dogru(g, b), ic)
    if canli: s = g.addsh(s, g.node('ShaderNodeBsdfGlossy', {'Color': (canli * .55,) * 3, 'Roughness': .1}))
    g.out(s); return m, mb
def kontur_malzeme(ad, renk, guc=1.):
    m, g = material(ad); a = g.node('ShaderNodeNewGeometry', out='Backfacing'); lp = g.node('ShaderNodeLightPath', out='Is Camera Ray'); aov(g, 'filiz', a); aov(g, 'parilti', a); g.out(g.mixsh(g.transp(), g.emit(dogru(g, g.vec(*renk)), guc), a * lp)); return m
def konturlar(): return dict(kg=kontur_malzeme('kont_g', (.61, 1, .77)), kb=kontur_malzeme('kont_b', (.45, .98, .68)))
_ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
def _seg(P, a, b): e = b - a; t = np.clip(((P - a) @ e) / max(e @ e, 1e-9), 0, 1); return np.linalg.norm(P - a - t[:, None] * e, axis=1), t
def _bez(v, a, b, c, w):
    a, b, c = (np.array(q, float) for q in (a, b, c)); u = a; d = np.full(len(v), 1e9)
    for i in range(1, 9): t = i / 8; q = (a * (1 - t) + c * t) * (1 - t) + (c * (1 - t) + b * t) * t; d = np.minimum(d, _seg(v, u, q)[0]); u = q
    return d - w
class Parlama:
    """Bakış yönüne göre kayan parlama lekeleri: köşe başına uzaklık alanı ('pd'), her karede güncellenir."""
    def __init__(s, f): s.f = f; s.P = np.concatenate([DATA['yesil_p'], DATA['kol_p']]); s.K = np.concatenate([DATA['yesil_k'], np.full(len(DATA['kol_k']), 3)]); s.B = DATA['biyik_p']; [o.data.attributes.new('pd', 'FLOAT', 'POINT') for o in (f.g, f.b)]; s.i0 = np.nonzero((s.K == 0) & (s.P[:, 1] < 650))[0]; s.i4 = np.nonzero((s.K == 4) & (s.P[:, 1] < 100))[0]
    def guncelle(s, cam):
        q = s.f.ob.matrix_world.to_quaternion() @ s.f.son['kok'][1] @ s.f.son['ust'][1]; M = np.array((cam.matrix_world.to_quaternion().inverted() @ q).to_matrix()); sag, geri = M[0], M[2]; cs = M[0, 0]; pd = np.full(len(s.P), 99., np.float32)
        o = s.P[s.i0]; t0 = np.clip((o[:, 1] - 420) / 230, 0, 1); t0 = t0 * t0 * (3 - 2 * t0); of = np.stack([-5 * t0, 0 * t0, -28 * t0], 1); v = np.stack([(o - of) @ sag, o[:, 1]], 1); ar = _ss(.96, .86, cs) * _ss(.15, .4, cs) if cs < .96 else 0.
        d = _bez(v - np.array([5., 22.]) * ar, (-86, 541), (-36, 574), (-66, 564), 9); g2 = _ss(.94, .98, cs) + (1 - _ss(.2, .35, cs)); d = np.minimum(d, _bez(v, (-106, 516), (-102, 522), (-104, 519), 8 * max(g2, .01)) + (0 if g2 > .02 else 99)); d = np.minimum(d, _bez(v, (130, 298), (83, 227), (117, 256), 9)); pd[s.i0] = d
        o = s.P[s.i4]; v = np.stack([(o - np.stack([np.where(o[:, 0] < 0, -95., 95.), 0 * o[:, 0], 0 * o[:, 0] + 21], 1)) @ sag, o[:, 1]], 1); pd[s.i4] = _bez(v, (-36, 49), (6, 59), (-18, 60), 7.5); s.f.g.data.attributes['pd'].data.foreach_set('value', pd)
        B = np.full(len(s.B), 99.)
        for l in EK['leke']:
            q = []
            for x, y, z, R, a1, a2, a3, b1, b2, b3 in l['p']: a = np.array([a1, a2, a3]); w = geri * .72 + np.array([b1, b2, b3]) * .62; w = w - a * (w @ a); q.append(np.array([x, y, z]) + w / np.linalg.norm(w) * R)
            for i in range(5): d, t = _seg(s.B, q[i], q[i + 1]); B = np.minimum(B, d - l['w'] * (.55 + .45 * np.sin(np.pi * (i + t) / 5)))
        s.f.b.data.attributes['pd'].data.foreach_set('value', B.astype(np.float32)); s.f.g.data.update_tag(); s.f.b.data.update_tag()
