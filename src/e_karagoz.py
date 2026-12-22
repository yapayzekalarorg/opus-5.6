"""KARAGÖZ sahnesi: hesaplanmış perde görüntüsü ışık veren bir düzlemdir; kadife perdeleri ve seyirci filizleri o aydınlatır."""
from evren import *; from nodes import *; from cel import *; from e_ev import gur
EN = 2.196; BOY = EN * 9 / 16; MZ = .54
def kare_resmi(yol, ad='kare'):
    im = bpy.data.images.load(yol, check_existing=False); im.colorspace_settings.name = 'sRGB'; return im
class Bu(Evren):
    ad = 'karagoz'; ornek = 32
    def ayar(s): return dict(bounces=(4, 2, 2, 2))
    def kamera(s, k):
        t = k / 30; d = K.ara(k, [(262, 3.05), (300, 3.55), (318, 4.35), (334, 4.30), (357, 3.05)]); y = K.ara(k, [(262, MZ), (318, .40), (334, .40), (357, MZ)]); e = float(K.ss(262, 285, k) * (1 - K.ss(345, 357, k))); x = -.16 * np.sin((k - 262) / 95 * np.pi) * e; h = np.array([0, MZ - .10 * float(K.ss(280, 318, k) * (1 - K.ss(334, 357, k))), 0]); return np.array([x, float(y), float(d)]) + K.EL_(t) * e * 1.5, h, 50., float(d), .022 * e + 1e-4
    def kur(s):
        S = s.sahne; W, g = world(S); g.out(g.node('ShaderNodeBackground', {0: (.10, .07, .12), 1: .035}), kind='ShaderNodeOutputWorld')
        s.m, g = material('perde'); uv = g.coord('UV'); s.n = g.raw('ShaderNodeTexImage', {0: uv}, interpolation='Cubic', extension='EXTEND'); g.out(g.emit(V(g.nt, s.n.outputs[0]), 1.25)); N = 140; x = np.linspace(-.5, .5, N); X, Z_ = np.meshgrid(x, x, indexing='ij'); s.X, s.Z = X, Z_; o = s.p = izgara('perde', X * EN, 0 * X, Z_ * BOY + MZ, s.m); u = o.data.uv_layers.new(name='UV'); li = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', li); q = np.stack([X.ravel() + .5, Z_.ravel() + .5], 1); u.data.foreach_set('uv', q[li].astype(np.float32).ravel())
        mk, g = material('kadife'); o_ = g.coord('Object'); g.out(g.principled(Base_Color=g.mix((.34, .012, .018), (.55, .030, .030), g.noise(o_, 9, 4)), Roughness=.75, Sheen_Weight=1., Sheen_Roughness=.35, Sheen_Tint=(1., .45, .35), Normal=g.bump(g.noise(o_, 260, 2), .15, .002)))
        for y in (-1, 1): u = np.linspace(0, 1, 260); w = np.linspace(0, 1, 60); U, Wd = np.meshgrid(u, w, indexing='ij'); top = .10 + .34 * np.exp(-((Wd - .36) / .16) ** 2); XX = y * (EN / 2 - .035 + U * (1.05 - .52 * np.exp(-((Wd - .36) / .11) ** 2)) + .02 * np.sin(Wd * 5)); YY = -.10 - .055 * np.sin(U * 58 + 3 * np.sin(Wd * 2.2)) - .02 * np.sin(U * 131) - .05 * U; izgara('yan', XX, YY, -.55 + Wd * 2.6, mk)
        u = np.linspace(-1, 1, 700); w = np.linspace(0, 1, 40); U, Wd = np.meshgrid(u, w, indexing='ij'); dal = abs(np.sin(U * np.pi * 3.5)); alt = MZ + BOY / 2 - .015 + .16 * (1 - dal ** .7) ; izgara('ust', U * 2.2, -.19 - .035 * np.sin(U * 150) * (.3 + Wd), alt + (1.9 - alt) * Wd, mk)
        ms, g = material('sirma'); g.out(g.principled(Base_Color=(.80, .50, .16), Metallic=1., Roughness=.32)); a = np.linspace(-1, 1, 900); boru('sirma', np.stack([a * 2.2, -.235 - .035 * np.sin(a * 150) * .3, MZ + BOY / 2 - .015 + .16 * (1 - abs(np.sin(a * np.pi * 3.5)) ** .7)], 1), .010, 8, ms)
        for i in range(-3, 4): x0 = i / 3.5 * 2.2; z0 = MZ + BOY / 2 + .14; donel('puskul', [(.0, .03), (.018, .02), (.012, .0), (.026, -.02), (.034, -.11), (0, -.11)], 20, ms).location = (x0, -.25, z0)
        ma, g = material('ahsap'); o_ = g.coord('Object'); lf = g.noise(g.vmath('MULTIPLY', o_, (2.5, 26, 26)), 3, 6, .6); g.out(g.principled(Base_Color=g.mix((.10, .035, .014), (.23, .095, .035), lf), Roughness=.35, Normal=g.bump(lf, .2, .004)))
        for x, z, a, b, c in ((0, MZ - BOY / 2 - .055, 4.6, .11, .34), (0, MZ - BOY / 2 - .36, 4.8, .50, .20)): bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -.10, z)); o = bpy.context.object; o.scale = (a, c, b); o.data.materials.append(ma); b_ = o.modifiers.new('b', 'BEVEL'); b_.width = .02; b_.segments = 3
        isik('AREA', (-1.9, -2.6, 2.3), (-1.5, 0, .7), 26, .7, (1., .62, .34)); isik('AREA', (1.9, -2.6, 2.3), (1.5, 0, .7), 26, .7, (1., .62, .34)); isik('AREA', (0, -.5, -.75), (0, -2.2, .1), 5, 2.4, (1., .75, .42), size_y=.2)
        # seyirciler: küçük bıyıklı filizler
        mt, g = material('seyirci'); K_ = g.attr('K', 'Fac'); g.out(g.principled(Base_Color=g.mix((.05, .30, .17), (.012, .012, .012), K_.gt(9)), Roughness=.35, Coat_Weight=.4)); P = np.concatenate([DATA['yesil_p'], DATA['kol_p'], DATA['biyik_p']]) / BOYPX; F = np.concatenate([DATA['yesil_t'], DATA['kol_t'] + 87014, DATA['biyik_t'] + 96934]); kk = np.concatenate([np.zeros(96934), np.full(len(DATA['biyik_p']), 10.)]); V_ = np.stack([-P[:, 0], P[:, 2], P[:, 1]], 1); s.sey = []; r = np.random.default_rng(4); ilk = None
        for i in range(11):
            x = (i - 5) * .37 + r.uniform(-.05, .05); y = -1.05 - .42 * (i % 2) - r.uniform(0, .1); b = r.uniform(.40, .52)
            if ilk is None: o = ag('sey', V_, F, mt, True, dict(K=kk)); ilk = o.data
            else: o = bpy.data.objects.new('sey', ilk); bpy.context.scene.collection.objects.link(o)
            o.scale = (b, b, b); s.sey.append((o, x, y, r.random() * .5, r.uniform(-.25, .25))); o.location = (x, y, -.5)
    def anahtar(s, k):
        v = (k - 240) / 15 * np.pi
        for i, (o, x, y, f, d) in enumerate(s.sey):
            e = float(K.ss(362, 366, k)); o.location = (x, y, -.33 + .024 * abs(np.sin(v + f)) + .05 * float(K.ss(330, 334, k) * (1 - K.ss(340, 350, k)))); o.rotation_euler = (-.05 * np.sin(v + f), .07 * np.sin(v / 2 + f * 3), d); o.keyframe_insert('location', frame=k); o.keyframe_insert('rotation_euler', frame=k)
    def kare(s, k):
        p = f'{KOK}/cache/perde/{k:04d}.png'; e = s.n.image; s.n.image = kare_resmi(p); e and bpy.data.images.remove(e)
