"""NEON: yağmurlu gece, tuğla duvarda cam tüplerden Filiz tabelası. Dört duruş üst üste kurulu; yalnız biri yanar. Işık gerçekten tüplerden gelir."""
from evren import *; from nodes import *; from cel import *; from e_ev import ornekle, ico, gur
R = np.random.default_rng(17); NN = np.load(os.path.join(VERI, 'neon.npz')); ZK = .045        # tabelanın yerden yüksekliği
MNT, SRI, TRK, BYZ, MOR = (.03, 1., .30), (1., .50, .08), (.02, .75, 1.), (1., .80, .86), (1., .07, .22)
HARF = {'H': [[(0, 0), (0, 1)], [(.62, 0), (.62, 1)], [(0, .5), (.62, .5)]], 'A': [[(0, 0), (.33, 1), (.66, 0)], [(.13, .36), (.53, .36)]], 'P': [[(0, 0), (0, 1), (.38, 1), (.60, .88), (.60, .62), (.38, .50), (0, .50)]],
        'Ş': [[(.58, .84), (.44, .98), (.18, .98), (.03, .82), (.06, .62), (.52, .42), (.60, .22), (.44, .03), (.16, .02), (.0, .17)], [(.30, .0), (.28, -.10), (.38, -.15), (.30, -.25), (.20, -.22)]], 'U': [[(0, 1), (0, .24), (.12, .04), (.31, 0), (.50, .04), (.62, .24), (.62, 1)]], '!': [[(.1, 1), (.1, .30)], [(.1, .08), (.1, .0)]]}
def yumusat(p, n=60):
    p = np.array(p, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); q = np.stack([np.interp(np.linspace(0, d[-1], n), d, p[:, i]) for i in range(2)], 1)
    for _ in range(3): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q
class Bu(Evren):
    ad = 'neon'; ornek = 56
    def ayar(s): return dict(bounces=(5, 3, 4, 3))
    def tup(s, ad, yollar, renk, derin=0., r=.0072):
        """Bir devre: aynı anda yanan tüpler. Yanma 'guc' düğümüyle anahtarlanır"""
        m, g = material('n_' + ad); u0 = g.val(0., 'guc'); kam = g.node('ShaderNodeLightPath', out='Is Camera Ray'); u = u0 * (1. - kam * .80); em = g.emit(renk, u); w = g.node('ShaderNodeLayerWeight', {'Blend': .35}, out='Facing'); cam = g.node('ShaderNodeBsdfGlossy', {'Color': (.35, .37, .38), 'Roughness': .08}); g.out(g.addsh(g.mixsh(g.emit(g.mix(renk, (1, 1, 1), .24), u * 1.9), em, w.ss(.02, .62)), g.mixsh(g.transp(), g.mixsh(g.principled(Base_Color=(.10, .105, .11), Roughness=.15), cam, .25), u0.ss(.0, 1.) * .55 + .13))); V_, F_, n = [], [], 0; U_, G_, q0 = [], [], 0
        for p, kap in yollar:
            P = np.stack([p[:, 0], np.full(len(p), -.030 - derin), p[:, 1] + ZK], 1)
            if not kap: P = np.concatenate([[P[0] + [0, .045, 0]], P, [P[-1] + [0, .045, 0]]])
            v, f = boru('', P, r, 10, kapali=kap, ag_=False); V_.append(v); F_.append(f + n); n += len(v)
            if not kap:
                for e in (P[:3], P[-3:]): v, f = boru('', e, r * 1.25, 8, ag_=False); U_.append(v); G_.append(f + q0); q0 += len(v)
        o = ag('t_' + ad, np.concatenate(V_), np.concatenate(F_), m); U_ and ag('u_' + ad, np.concatenate(U_), np.concatenate(G_), s.siyah); s.dev[ad] = m; return o
    def kur(s):
        S = s.sahne; W, g = world(S); g.out(g.node('ShaderNodeBackground', {0: (.05, .075, .16), 1: .10}), kind='ShaderNodeOutputWorld'); s.dev = {}
        isik('AREA', (-3.4, -3.0, 3.6), (-.4, 0, .3), 120, 1.4, (1., .50, .24)); isik('AREA', (4.5, -1.2, 2.6), (.5, 0, .5), 80, 1.6, (.25, .45, 1.))
        s.siyah, g = material('siyah'); g.out(g.principled(Base_Color=(.012, .012, .013), Roughness=.4))
        # duvar
        m, g = material('tugla'); o = g.coord('Object'); x, y, z = o.xyz(); b = g.raw('ShaderNodeTexBrick', {0: g.vec(x, z, 0), 'Scale': 1., 'Mortar Size': .010, 'Mortar Smooth': .25, 'Brick Width': .235, 'Row Height': .078, 'Color1': (0, 0, 0), 'Color2': (1, 1, 1)}, offset=.5); fac = V(g.nt, b.outputs[1]); rk = V(g.nt, b.outputs[0]).xyz()[0]; n = g.noise(o, 9., 7, .65); n2 = g.noise(o, 60., 5, .7); lk = g.noise(o, 1.1, 5, .6); c = g.mix((.085, .024, .016), (.19, .062, .040), rk * .7 + n * .4); c = g.mix(c, (.035, .020, .018), lk.ss(.52, .72) * .8); c = g.mix(c, (.12, .11, .10), fac * .8); ys = g.noise(g.vmath('MULTIPLY', o, (6., 1, .7)), 1.4, 4, .6).ss(.48, .62); g.out(g.principled(Base_Color=g.mix(c, g.scale(c, .5), ys * .7), Roughness=.80 - ys * .55, Normal=g.bump((1. - fac) * 1.0 + n * .35 + n2 * .22, .9, .018))); q = np.linspace(-6, 6, 2); X, Z_ = np.meshgrid(q, np.linspace(-.1, 5, 2), indexing='ij'); izgara('duvar', X, 0 * X + .16, Z_, m)
        # ıslak yer
        m, g = material('asfalt'); s.yerm = m; o = g.coord('Object'); x, y, z = o.xyz(); n = g.noise(o, 1.15, 5, .55); su = (n + g.noise(o, 5., 3) * .12 - y.abs() * .015).ss(.40, .50); tn = g.voronoi(o, 70., out='Distance'); t2 = g.noise(o, 130., 3, .7); s.hal = []; h = g.val(0.) * 1.
        for i in range(16):                                        # yağmur halkaları
            cx, cy, fz = R.uniform(-1.5, 1.5), R.uniform(-1.9, .1), R.random(); T = g.val(0., 'yag%d' % i); d = g.vmath('DISTANCE', o, (cx, cy, 0), out='Value'); h = h + ((d - T * .34) * 90.).cos() * ((d - T * .34).abs() * -22.).exp() * (1. - T) * T.ss(0., .08); s.hal.append((fz, .55 + .35 * R.random()))
        nb = g.bump(tn * .7 + t2 * .5, .55, .006); ns = g.bump(h * .5 + g.noise(o, 6., 2, w=g.val(0., 'zaman')) * .6, .22, .010); g.out(g.mixsh(g.principled(Base_Color=(.018, .019, .022), Roughness=.42, Normal=nb), g.principled(Base_Color=(.004, .005, .006), Roughness=.025, Specular_IOR_Level=.75, Normal=ns), su)); q = np.linspace(-7, 7, 2); X, Y = np.meshgrid(q, np.linspace(-5, .16, 2), indexing='ij'); izgara('yer', X, Y, 0 * X, m)
        # sac pano ve bıyık levhası
        mp, g = material('pano'); o = g.coord('Object'); n = g.noise(o, 7., 6, .7); pas = g.noise(o, 2.6, 6, .65).ss(.60, .72); g.out(g.principled(Base_Color=g.mix(g.mix((.010, .040, .030), (.016, .058, .042), n), (.10, .035, .015), pas), Roughness=g.mix((.28,) * 3, (.8,) * 3, pas).xyz()[0], Coat_Weight=.5, Normal=g.bump(n, .2, .003)))
        mb, g = material('emaye_b'); g.out(g.principled(Base_Color=(.004, .005, .006), Roughness=.08, Coat_Weight=1.))
        def levha(ad, P, y0, y1, mat):
            c = bpy.data.curves.new(ad, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = (y1 - y0) / 2; c.bevel_depth = .003; sp = c.splines.new('POLY'); P = P[::2]; sp.points.add(len(P) - 1); sp.points.foreach_set('co', np.stack([P[:, 0], P[:, 1], 0 * P[:, 0], 0 * P[:, 0] + 1], 1).astype(np.float32).ravel()); sp.use_cyclic_u = True; o = bpy.data.objects.new(ad, c); bpy.context.scene.collection.objects.link(o); o.rotation_euler = (np.pi / 2, 0, 0); o.location = (0, (y0 + y1) / 2, ZK); c.materials.append(mat); return o
        levha('pano', NN['pan'], .035, .06, mp); s.lev = [levha('biyikp%d' % i, NN['bp%d' % i], -.012 - .010 * i, .004 - .010 * i, mb) for i in range(4)]; [ag('ayak', *boru('', np.array([[x, .06, z], [x, .17, z]]), .012, 10, ag_=False), s.siyah) for x, z in ((-.12, .2), (.12, .2), (-.2, .8), (.2, .75))]
        yol = lambda ad: [(lambda a: (a[:-1].reshape(-1, 2), bool(a[-1])))(NN[f'{ad}_{j}']) for j in range(int(NN[ad + '_n']))]
        for i in range(4):
            d = .010 * i
            for ad, rk, r in (('govde', MNT, .0078), ('yap', MNT, .0078), ('kol', TRK, .0066), ('damar', (.55, 1., .62), .0050), ('biyik', BYZ, .0052), ('yuz', SRI, .0050)): s.tup(f'{ad}{i}', yol(f'{ad}{i}'), rk, d + (.012 if ad == 'biyik' else .006 if ad == 'yuz' else 0), r)
        # harfler ve tohumlar
        for i, (c, x, z, b) in enumerate((('H', -1.02, .34, .25), ('A', -.815, .37, .25), ('P', -.60, .40, .25), ('Ş', .50, .40, .27), ('U', .715, .37, .27), ('!', .93, .34, .27))): s.tup('harf%d' % i, [(yumusat(q) * b + [x, z], False) for q in HARF[c]], MOR, 0., .0095)
        for i, (x, z, a, b) in enumerate(((.93, 1.02, -.5, .20), (.66, .98, .35, .20), (.46, .80, -.4, .19), (.10, .55, .25, .17))):
            c, n = np.cos(a), np.sin(a); D_ = lambda p: np.stack([np.array(p)[:, 0] * c - np.array(p)[:, 1] * n, np.array(p)[:, 0] * n + np.array(p)[:, 1] * c], 1) * b + [x, z] - np.array([[-n, c]]) * b * .0; L = [(D_(yumusat([(0, -.62), (.02, -.2), (0, .1)], 12)), False)] + [(D_(yumusat([(0, .1), (.52 * np.cos(t), .1 + .52 * np.sin(t))], 8)), False) for t in np.linspace(.12, np.pi - .12, 7)]; s.tup('tohum%d' % i, L, SRI, .03 if i == 3 else 0., .0050)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-1.38, .10, .95)); o = bpy.context.object; o.scale = (.22, .12, .30); o.data.materials.append(s.siyah); mo, g = material('boru'); g.out(g.principled(Base_Color=(.10, .10, .11), Metallic=.8, Roughness=.35)); boru('oluk', np.array([[1.50, .08, -.05], [1.50, .08, 5]]), .055, 24, mo); boru('kablo', np.stack([np.linspace(-1.28, -.35, 40), np.full(40, .10), .98 - .16 * np.sin(np.linspace(0, np.pi, 40))], 1), .009, 8, s.siyah)
        # yağmur ve kıvılcım
        my, g = material('yagmur'); g.out(g.mixsh(g.transp(), g.node('ShaderNodeBsdfGlossy', {'Color': (.9, .95, 1.), 'Roughness': .15}), .5)); n = 420; s.yp = np.stack([R.uniform(-2, 2, n), R.uniform(-2.4, .08, n), R.uniform(0, 3, n), R.uniform(4.2, 5.4, n)], 1); s.yo = ag('yagmur', np.zeros((n * 4, 3)), np.arange(n * 4).reshape(-1, 4), my, False)
        mk, g = material('kiv'); s.mk = mk; g.out(g.emit((1., .55, .18), 60.)); n = 150; s.kv = np.stack([R.normal(0, 1.1, n), -abs(R.normal(.9, .7, n)), R.normal(.9, 1.1, n), R.integers(0, 6, n), R.uniform(.2, .55, n)], 1); s.ko = ag('kiv', np.zeros((n * 4, 3)), np.arange(n * 4).reshape(-1, 4), mk, False); s.kn = np.array([(-.9, .5), (-.5, .5), (.6, .5), (.9, .45), (-.1, .85), (.15, .3)])
    def durum(s, k):
        """Hangi duruş ve yüz yanıyor"""
        if k < 484: return 3
        if k < 492: return 0
        if k < 570: return int((k - 480) // 15) % 2 if k < 560 else 0
        if k < 577: return 2
        if k < 582: return 0
        if k < 599: return 2
        return 3
    def anahtar(s, k):
        d = s.durum(k); r = np.random.default_rng(int(k) * 7 + 3); ac = float(K.ss(478, 484, k)); tit = 1. - .04 * r.random(); al = 1.
        if 486 <= k <= 491: al = (.15, 1., .1, .8, .3, 1.)[k - 486]                    # ilk yanış: titreyerek
        if k >= 602: al = 0. if (k >= 610 or r.random() < .45) else r.uniform(.3, 1.6)
        if 599 <= k < 602: al = 2.4
        G_ = 9.; gec = {i: 0. for i in range(4)}; gec[d] = 1.; once = s.durum(k - 1)
        for i in range(4):
            for ad, g in (('govde', 1.), ('yap', 1.), ('kol', 1.), ('damar', .8), ('biyik', .62), ('yuz', 1.25)): s.deger(s.dev[f'{ad}{i}'], 'guc', .015 + G_ * g * al * gec[i] * tit, k)
        for i, o in enumerate(s.lev): o.scale = (1., 1., 1.) if i == d else (1e-4,) * 3; o.keyframe_insert('scale', frame=k)
        for i, t in enumerate((570, 577, 585, 592, 596, 599)): v = 1. if k >= t else (.9 if 492 <= k < 494 + i else 0.); v *= (1. if k > t + 3 or k < t or (k - t) != 1 else .3); s.deger(s.dev['harf%d' % i], 'guc', .015 + 11. * v * al, k)
        N = [540, 548, 555, 562, 602]
        for i in range(4): v = 1. if N[i] <= k < N[i + 1] else 0.; s.deger(s.dev['tohum%d' % i], 'guc', .015 + 8. * v * al * (1 if i < 3 else (.55 + .45 * np.sin(k * 1.5))), k)
        for i, (f, h) in enumerate(s.hal): s.deger(s.yerm, 'yag%d' % i, float((k / 30 / h + f) % 1), k)
        s.deger(s.yerm, 'zaman', k * .03, k)
    def dogrula(s):
        super().dogrula(); [dogrusal(m.node_tree, sabit=True) for m in (*s.dev.values(), s.yerm)]; [dogrusal(o, sabit=True) for o in s.lev]
    def kare(s, k):
        p = s.yp; z = (p[:, 2] - p[:, 3] * k / 30) % 3.; w = .0009; L = .085; V_ = np.stack([np.stack([p[:, 0] - w, p[:, 1], z], 1), np.stack([p[:, 0] + w, p[:, 1], z], 1), np.stack([p[:, 0] + w, p[:, 1], z + L], 1), np.stack([p[:, 0] - w, p[:, 1], z + L], 1)], 1); s.yo.data.vertices.foreach_set('co', V_.astype(np.float32).ravel()); s.yo.data.update_tag(); s.yo.data.update()
        t = (k - 600) / 30; v = s.kv; b = s.kn[v[:, 3].astype(int)]
        if t > 0: P = np.stack([b[:, 0] + v[:, 0] * t, -.05 + v[:, 1] * t, b[:, 1] + v[:, 2] * t - 3.2 * t * t], 1); H = np.stack([v[:, 0], v[:, 1], v[:, 2] - 6.4 * t], 1); H = H / np.linalg.norm(H, axis=1)[:, None] * .035; c = np.array([.0016, 0, .0016]) * (t < v[:, 4])[:, None]; V_ = np.stack([P - c, P + c, P + H * (t < v[:, 4])[:, None] + c * .3, P + H * (t < v[:, 4])[:, None] - c * .3], 1)
        else: V_ = np.zeros((len(v), 4, 3)) - 9
        s.ko.data.vertices.foreach_set('co', V_.astype(np.float32).ravel()); s.ko.data.update()
