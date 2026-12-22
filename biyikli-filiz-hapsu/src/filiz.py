"""Onaylı Filiz (filiz3d.js) Blender'da: aynı geometri, aynı 16 kemik, aynı duruş matematiği.
Model uzayı: px, y yukarı, +z öne. Armatür nesnesi bunu Blender'a çevirir (z yukarı, ön = -Y). 1 birim = Filiz'in boyu."""
import bpy, numpy as np, json, os
from mathutils import Matrix, Quaternion, Vector
KOK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); VERI = os.path.join(KOK, 'veri')
BOYPX = 1135.; PI2 = 2 * np.pi
KEM = dict(kok=(None, 0, 0, 0), ust=('kok', 0, 175, 0), yaprak_sol=('ust', -8, 648, -28), yaprak_sol_uc=('yaprak_sol', -92, 880, -60), yaprak_sag=('ust', -2, 648, -28), yaprak_sag_uc=('yaprak_sag', 130, 770, -90), biyik_sol=('ust', -30, 412, 150), biyik_sag=('ust', 46, 412, 150),
           omuz_sol=('ust', -157, 394, -40), dirsek_sol=('omuz_sol', -186, 322, -63), omuz_sag=('ust', 157, 394, -40), dirsek_sag=('omuz_sag', 186, 322, -63), kalca_sol=('kok', -60, 190, -6), bilek_sol=('kalca_sol', -73, 62, 2), kalca_sag=('kok', 60, 190, -6), bilek_sag=('kalca_sag', 73, 62, 2))
AD = list(KEM); R0 = {k: np.array(v[1:], float) for k, v in KEM.items()}; UST = {k: v[0] for k, v in KEM.items()}
YUZLER = json.load(open(os.path.join(VERI, 'yuzler.json')))
DATA = {k: v for k, v in np.load(os.path.join(VERI, 'filiz.npz')).items()}
EK = json.load(open(os.path.join(VERI, 'filiz_ek.json')))
def cl(x): return min(1., max(0., x))
def eul(x, y, z): x, y, z = float(x), float(y), float(z); return Quaternion((1, 0, 0), x) @ Quaternion((0, 1, 0), y) @ Quaternion((0, 0, 1), z)          # three.js XYZ
def poz(p, yay=None):
    """filiz3d.js poz() ile aynı. Dönüş: ({kemik:[konum farkı, quaternion, ölçek]}, (sx,sy,sz), y)"""
    g = lambda k, d=0.: p.get(k, d); r, s, c, h, sv, sl, hop, t, w = g('kos'), np.sin(g('faz')), np.cos(g('faz')), g('hava'), g('sevin'), g('selam'), g('hop'), g('nefes'), g('salla')
    dur = (1 - r) * (1 - h); se = np.sin(t * PI2 / 2.6); ez = g('ez', 1.); m = np.sqrt(ez); B = {k: [np.zeros(3), Quaternion(), 1.] for k in AD}
    B['ust'][0][1] = r * 7 * abs(s) + dur * 2.2 * se; B['ust'][1] = eul(r * .17 + g('yat') * h + g('egx'), -r * .16 * s + g('egy'), r * .05 * c + sl * .035 * np.sin(w * PI2 / 1.3) + g('egz'))
    for i, a in enumerate(('sol', 'sag')):
        e = 1 if i else -1; q = e * s * .74 * r + h * (.42 if i else -.62) - hop * .22; B['kalca_' + a][1] = eul(q, 0, -e * .10 * hop); B['bilek_' + a][0][1] = r * 34 * max(0, -e * c) + h * 16; B['bilek_' + a][1] = eul(-q * .55 + h * .25 + hop * .35, 0, 0)
        q = -e * s * r; on = .62 * q if q < 0 else q; ka = max(sv, 0 if i else sl); sa = 0 if i else sl; B['omuz_' + a][0][1] = 34 * ka
        B['omuz_' + a][1] = eul(-.05 * dur * se + on * .85 - .18 * h, 0, e * (.10 * r + .95 * h * (1 - ka) + (2.36 + (0 if sa and not sv else .16 * np.sin(w * PI2 / .31 + i))) * ka + .03 * dur * se))
        B['dirsek_' + a][1] = eul(-(.62 + .28 * (1 if q < 0 else 0) * abs(q)) * r - .25 * h * (1 - ka), 0, e * (.22 * sv + sa * (1 - sv) * (.10 + .42 * np.sin(w * PI2 / .65))))
    Y = yay if yay is not None else np.zeros((6, 3)); es = lambda k, G: .022 * np.sin(t * PI2 / G + k)
    ek = dict(yaprak_sol=(0, 0, es(0, 2.6)), yaprak_sol_uc=(es(1, 1.7333), 0, 0), yaprak_sag=(0, 0, es(2, 2.6)), yaprak_sag_uc=(es(3, 1.7333), 0, 0), biyik_sol=(0, 0, 0), biyik_sag=(0, 0, 0)); kk = p.get('kemik', {})
    for j, k in enumerate(ek): B[k][1] = eul(*(Y[j] + np.array(ek[k]) + np.array(kk.get(k, (0, 0, 0)))))
    for k, v in kk.items():
        if k not in ek: B[k][1] = B[k][1] @ eul(*v)
    for k, v in p.get('olcek', {}).items(): B[k][2] = v
    for k, v in p.get('kay', {}).items(): B[k][0] = B[k][0] + np.array(v, float)
    for i, k in enumerate(('kol_sol', 'kol_sag')):
        if k in p: kol(B, i, *p[k])                                                                                # (hedef px, kutup, ağırlık)
    return B, (1 / m, ez, 1 / m), (g('y') + r * .0315 * abs(s))
EL = [Vector((-228, 204, -36)), Vector((228, 204, -36))]
def kol(B, i, hedef, kutup, w=1., cek=1.32):
    a = ('sol', 'sag')[i]; o, d = 'omuz_' + a, 'dirsek_' + a; P = Vector(R0[o]); D = Vector(R0[d]); u = D - P; b = EL[i] - D; v = Vector(hedef) - P; L = v.length; la, lb = u.length, b.length
    k = min(cek, max(1., L / ((la + lb) * .985))); la *= k; lb *= k; L = min(L, (la + lb) * .998); n = v.normalized(); c = (la * la + L * L - lb * lb) / (2 * la * L); s = np.sqrt(max(0, 1 - c * c)); q = Vector(kutup); q = (q - n * q.dot(n)).normalized()
    E = n * la * c + q * la * s; H = n * L - E; q1 = u.normalized().rotation_difference(E.normalized()); q2 = q1.inverted() @ b.normalized().rotation_difference(H.normalized())
    q2 = q1.inverted() @ (q1 @ b.normalized()).rotation_difference(H.normalized()) @ q1; B[o][1] = B[o][1].slerp(q1, w); B[d][1] = B[d][1].slerp(q2, w); B[o][2] = 1 + (k - 1) * w; B[o][0] = B[o][0] * (1 - w)
YT = [((-.1, 1, 0), 2.1, .13, 1.15), ((-.05, 1, 0), 2.9, .12, .8), ((.75, .6, -.25), 2.0, .13, 1.2), ((.95, .2, -.25), 2.7, .12, .9), ((-1, 0, 0), 4.2, .16, .95), ((1, 0, 0), 4.2, .16, .95)]
def yay_coz(yol, t0, t1, HZ=240):
    """yol(t)->(x,y,z,ry) boy birimi, y yukarı. Kök ivmesinden yaprak/bıyık açıları. Dönüş: t -> (6,3)"""
    n = int(np.ceil((t1 - t0) * HZ)) + 2; X = np.array([yol(t0 + (i - 1) / HZ) for i in range(n + 2)], float); k = HZ * HZ; ac = -np.clip((X[2:, :3] - 2 * X[1:-1, :3] + X[:-2, :3]) * k, -630, 630); dr = (X[2:, 3] - 2 * X[1:-1, 3] + X[:-2, 3]) * k; ry = X[1:-1, 3]
    c, s = np.cos(-ry), np.sin(-ry); A = np.stack([ac[:, 0] * c + ac[:, 2] * s, ac[:, 1], -ac[:, 0] * s + ac[:, 2] * c], 1); d = np.array([y[0] for y in YT], float); d /= np.linalg.norm(d, axis=1)[:, None]; w = np.array([y[1] for y in YT]) * PI2; cc = np.array([y[2] for y in YT]); g = np.array([y[3] for y in YT]); th = np.zeros((6, 3)); om = th.copy(); D = np.zeros((n, 6, 3))
    for i in range(n):
        T = np.cross(d, A[i]) * (g * 1.36)[:, None]; T[:, 1] -= dr[i] * .45 * g; om = (om + T / HZ - th * (w * w / HZ)[:, None]) * (1 - 2 * cc * w / HZ)[:, None]; th = th + om / HZ; L = np.linalg.norm(th, axis=1); D[i] = th * np.where(L > 1e-6, .62 * np.tanh(L / .62) / np.maximum(L, 1e-6), 1)[:, None]
    def f(t): u = min(n - 1.001, max(0., (t - t0) * HZ)); i = int(u); return D[i] * (1 - (u - i)) + D[i + 1] * (u - i)
    return f
class Filiz:
    def __init__(s, ad='F'):
        ar = bpy.data.armatures.new(ad); s.ob = bpy.data.objects.new(ad, ar); bpy.context.scene.collection.objects.link(s.ob); bpy.context.view_layer.objects.active = s.ob; bpy.ops.object.mode_set(mode='EDIT')
        for k in AD: e = ar.edit_bones.new(k); e.head = R0[k]; e.tail = R0[k] + np.array([0, 30., 0]); e.roll = 0; e.parent = ar.edit_bones.get(UST[k]) if UST[k] else None
        bpy.ops.object.mode_set(mode='OBJECT'); s.ob.rotation_mode = 'QUATERNION'; s.ad = ad; s.parca = {}
        for b in s.ob.pose.bones: b.rotation_mode = 'QUATERNION'
        s.ob.hide_render = True
    def ag(s, ad, P, F, wi, ww, attrs=None, mat=None, smooth=True, N=None):
        """Derili ağ. P px, F (n,3|4), wi/ww kemik indisleri ve ağırlıkları (0-255 ya da 0-1)."""
        me = bpy.data.meshes.new(s.ad + '_' + ad); n = len(P); F = np.asarray(F, np.int32); m = F.shape[1]; me.vertices.add(n); me.loops.add(F.size); me.polygons.add(len(F)); me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel()); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, F.size, m, dtype=np.int32)); me.update(calc_edges=True)
        if smooth: me.shade_smooth()
        me.attributes.new('o', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.asarray(P, np.float32).ravel())
        for k, v in (attrs or {}).items(): v = np.asarray(v, np.float32); me.attributes.new(k, 'FLOAT' if v.ndim == 1 else 'FLOAT_VECTOR', 'POINT').data.foreach_set('value' if v.ndim == 1 else 'vector', v.ravel())
        o = bpy.data.objects.new(s.ad + '_' + ad, me); bpy.context.scene.collection.objects.link(o); o.parent = s.ob; ww = np.asarray(ww); ww = (ww if ww.max() > 1.01 else np.round(ww * 255)).astype(int); wi = np.asarray(wi)
        for b, k in enumerate(AD):
            W = np.where(wi == b, ww, 0).sum(1)
            if not W.any(): continue
            g = o.vertex_groups.new(name=k)
            for v in np.unique(W[W > 0]): g.add(np.nonzero(W == v)[0].tolist(), v / 255., 'REPLACE')
        a = o.modifiers.new('iskelet', 'ARMATURE'); a.object = s.ob; a.use_deform_preserve_volume = False
        if mat: me.materials.append(mat)
        s.parca[ad] = o; return o
    def govde(s, mat=None, mat_b=None, kontur=None):
        """Onaylı üç parça: yesil + kol tek ağ, bıyık ayrı. kontur: ters kabuk malzemesi"""
        D = DATA; ny = len(D['yesil_p']); P = np.concatenate([D['yesil_p'], D['kol_p']]); F = np.concatenate([D['yesil_t'], D['kol_t'] + ny]); W = np.concatenate([D['yesil_w'], D['kol_w']]); I = np.concatenate([D['yesil_i'], D['kol_i']]); K = np.concatenate([D['yesil_k'], np.full(len(D['kol_k']), 3)]); N = np.concatenate([D['yesil_n'], D['kol_n']])
        s.g = s.ag('govde', P, F, I, W, dict(K=K), mat); s.b = s.ag('biyik', D['biyik_p'], D['biyik_t'], D['biyik_i'], D['biyik_w'], dict(K=D['biyik_k'] / 255.), mat_b)
        if kontur:
            for ad, p, f, i, w, n, d in (('kg', P, F, I, W, N, 4.4), ('kb', D['biyik_p'], D['biyik_t'], D['biyik_i'], D['biyik_w'], D['biyik_n'], 3.3)): s.ag(ad, p + n * d, f, i, w, None, kontur[ad])
        return s
    def koy(s, kare, x=0, y=0, z=0, ry=0, p=None, yay=None, donus=None):
        """Duruşu verilen kareye anahtarlar. x sağ, y yukarı, z öne (kameraya) boy birimi."""
        B, (sx, sy, sz), dy = poz(p or {}, yay); OL = 1 / BOYPX; x, y, z, ry, dy, sx, sy, sz = (float(v) for v in (x, y, z, ry, dy, sx, sy, sz)); q = Quaternion((0, 0, 1), ry) @ (donus or Quaternion()) @ Quaternion((1, 0, 0), np.pi / 2); o = s.ob; o.location = (x, -z, y + dy); o.rotation_quaternion = q; o.scale = (sx * OL, sy * OL, sz * OL); s.son = B
        for c in ('location', 'rotation_quaternion', 'scale'): o.keyframe_insert(c, frame=kare)
        for b in o.pose.bones:
            l, r, k = B[b.name]; l = [float(v) for v in l]; k = float(k) if np.ndim(k) == 0 else [float(v) for v in k]
            if hasattr(s, '_q') and b.name in s._q and s._q[b.name].dot(r) < 0: r = -r
            s.__dict__.setdefault('_q', {})[b.name] = r.copy(); b.location = l; b.rotation_quaternion = r; b.scale = (k, k, k) if np.isscalar(k) else k
            for c in ('location', 'rotation_quaternion', 'scale'): b.keyframe_insert(c, frame=kare)
    def dunya(s, kemik, nokta):
        """Güncel duruşta model noktasının (px) dünya konumu."""
        b = s.ob.pose.bones[kemik]; return s.ob.matrix_world @ (b.matrix @ (b.bone.matrix_local.inverted() @ Vector(nokta)))
def dogrusal(ob, sabit=False):
    ac = ob.animation_data and ob.animation_data.action
    if ac:
        for L in ac.layers:
            for st in L.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        n = len(fc.keyframe_points); fc.keyframe_points.foreach_set('interpolation', np.full(n, 0 if sabit else 1, np.int32)); fc.update()
