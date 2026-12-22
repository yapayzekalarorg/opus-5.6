"""HALKA evrenleri: aynı kamera, aynı duruş, başka madde. HAMUR (kare atlamalı canlandırma), VİTRAY, TEKNİK ÇİZİM.
866. kareden sonra saksıdaki ikili duruşu kullanılır (Filiz ve bebek)."""
from evren import *; from nodes import *; from cel import *; from e_ev import ornekle, ico, gur
def hsh(g, v, s=1.): return g.node('ShaderNodeTexWhiteNoise', {0: v}, out='Color')
class Halka(Evren):
    iki = 1                                                      # kaç karede bir duruş değişir
    def filiz_yap(s): raise NotImplementedError
    def kur(s): s.fz = s.filiz_yap('F'); s.bb = None; s.yay = yay_coz(K.boy_yol, 19.5, 30.2); s.dekor()
    def yuzmat(s, f): return [m for o in f.parca.values() for m in o.data.materials if m.node_tree.nodes.get('yuz')]
    def anahtar(s, k):
        q = k // s.iki * s.iki; f = s.fz; x, y, z, ry = K.yol(q); f.koy(k, x, y, z, ry, K.poz_(q), s.yay(q / 30)); [s.deger(m, 'yuz', YUZLER.index(K.yuz(k)), k) for m in s.yuzmat(f)]; [s.deger(m, 'kaynama', (k // 2) * 1.7, k) for m in bpy.data.materials if m.node_tree and m.node_tree.nodes.get('kaynama')]
        if max(s.hep) > 840:
            if s.bb is None: s.bb = s.filiz_yap('B')
            b = K.bebek(q); c = K.BEBEK; o = s.bb; o.koy(k, 0, 0, 0, -.28, b['p']); o.ob.scale = o.ob.scale * c['boy']; o.ob.location = (c['x'], -c['z'], b['y'] * c['boy']); [o.ob.keyframe_insert(a, frame=k) for a in ('scale', 'location')]; [s.deger(m, 'yuz', YUZLER.index(b['yuz']), k) for m in s.yuzmat(o)]
    def dogrula(s):
        super().dogrula(); [dogrusal(m.node_tree, sabit=True) for m in bpy.data.materials if m.node_tree and (m.node_tree.nodes.get('yuz') or m.node_tree.nodes.get('kaynama'))]
        if s.iki > 1: [dogrusal(f.ob, sabit=True) for f in (s.fz, s.bb) if f]
def parmak(g, o, sc):
    """Parmak izi ve bastırma çukurları"""
    k = g.val(0., 'kaynama'); q = g.vmath('ADD', g.vmath('MULTIPLY', o, (sc,) * 3), g.vec(k * .02, k * .013, k * .03)); d = g.voronoi(q, 1.); iz = ((d + g.noise(q, 1.5, 2) * .35) * 62.).sin() * d.ss(.62, .30); return iz * .16 + g.noise(q, 1.1, 3, .5) * 1.5 + g.noise(q, 7., 4, .6) * .28
def hamur_mal(ad, renk, r=.52, sc=1., koor='Object', w=.02):
    m, g = material(ad); o = g.attr('o') if koor == 'o' else g.coord(koor); h = parmak(g, o, sc); c = renk(g) if callable(renk) else g.vec(*renk); c = g.mix(g.scale(c, .88), c, g.noise(g.vmath('MULTIPLY', o, (sc * 2.,) * 3), 1., 3).ss(.3, .7)); g.out(g.principled(Base_Color=c, Roughness=r, Subsurface_Weight=.22, Subsurface_Radius=(.03, .02, .015), Subsurface_Scale=.6, Specular_IOR_Level=.42, Normal=g.bump(h, .85, w))); return m
class Hamur(Halka):
    ad = 'hamur'; ornek = 40; iki = 2
    def ayar(s): return dict(bounces=(5, 3, 2, 2))
    def filiz_yap(s, ad):
        D = DATA; f = Filiz(ad)
        def renk(g): t = taban(g); c = g.mix(srgb((.20, .82, .56)), srgb((.08, .78, .72)), t['turkuaz']); c = g.mix(c, srgb((.08, .78, .72)), t['eldiven']); c = g.mix(c, srgb((.86, .99, .84)), t['damar']); return g.mix(c, (.014, .016, .017), t['murekkep'])
        m = hamur_mal(ad + '_h', renk, .50, 1 / 75., 'o', .006); mb = hamur_mal(ad + '_hb', (.016, .017, .019), .38, 1 / 60., 'o', .006); f.govde(m, mb); r = np.random.default_rng(3)
        for o, a in ((f.g, 5.), (f.b, 5.5)):
            n = len(o.data.vertices); c = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); nn = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('normal', nn); nn = nn.reshape(-1, 3); W = r.normal(size=(9, 3)) / 38.; h = sum(np.sin(c @ W[i] + i * 1.7) for i in range(9)) / 3; o.data.vertices.foreach_set('co', (c + nn * (h * a)[:, None]).ravel())
        return f
    def dekor(s):
        S = s.sahne; W, g = world(S); g.out(g.node('ShaderNodeBackground', {0: (.80, .88, 1.), 1: .38}), kind='ShaderNodeOutputWorld'); isik('AREA', (-2.8, -2.6, 3.8), (0, .2, .3), 430, 1.1, (1., .90, .76)); isik('AREA', (3.4, -2., 2.4), (0, 0, .5), 80, 2.4, (.80, .88, 1.)); R = np.random.default_rng(12)
        q = np.linspace(-5, 5, 260); X, Y = np.meshgrid(q, np.linspace(-3.2, 3.0, 170), indexing='ij'); rr = np.hypot(X, Y); d = K.ss(1.0, 2.2, rr); Z_ = d * (.20 * np.sin(X * 1.1 + 1) * np.cos(Y * .8) + .24 * np.clip(Y, 0, 3)) + .03 * (gur(X * 2.2 + 9, Y * 2.2 + 9, 3, 3) - .5); s.zy = (X, Y, Z_); izgara('yer', X, Y, Z_ - .005, hamur_mal('h_yer', srgb((.98, .74, .36)), .55, 3.2, w=.05))
        # gök: yan yana dizilmiş, girdaplanmış hamur ruloları
        P = [srgb(c) for c in ((.16, .36, .72), (.26, .54, .86), (.50, .76, .94), (.94, .95, .92), (.20, .28, .58), (.36, .66, .88))]; ms = [hamur_mal('h_g%d' % i, c, .5, 3., w=.04) for i, c in enumerate(P)]; MR = [(-1.55, 1.55, .52, 3.6), (.45, 2.35, .55, -3.4), (2.3, .70, .50, 3.2), (-2.9, .5, .45, -3.)]
        for i, z0 in enumerate(np.arange(-.5, 4.0, .098)):
            x = np.linspace(-4.6, 4.6, 420); z = z0 + .07 * np.sin(x * 1.5 + z0 * 1.2)
            for cx, cz, sg, a in MR: dx, dz = x - cx, z - cz; q = a * np.exp(-(dx * dx + dz * dz) / (sg * sg)); x, z = cx + dx * np.cos(q) - dz * np.sin(q), cz + dx * np.sin(q) + dz * np.cos(q)
            p = np.stack([x, 2.75 + .02 * np.sin(x * 5 + i), z], 1); boru('rulo', p, .056 * (1 + .10 * np.sin(np.linspace(0, 90, 420) + i)), 14, ms[(i * 5 + i // 3) % 6])
        a = np.linspace(0, 5.2 * 2 * np.pi, 420); r = .018 + .0125 * a; boru('gunes', np.stack([1.32 + r * np.cos(a), np.full(420, 2.58), 1.52 + r * np.sin(a)], 1), .046, 14, hamur_mal('h_gun', srgb((.99, .62, .14)), .45, 3., w=.04))
        for i in range(13): f = i / 13 * 2 * np.pi; o = ico(4, 60 + i, .04, (2.6, 1, 1)); o.scale = (.045, .045, .045); o.location = (1.32 + .60 * np.cos(f), 2.56, 1.52 + .60 * np.sin(f)); o.rotation_euler = (0, -f, 0); o.data.materials.append(bpy.data.materials['h_gun'])
        zf = lambda x, y: float(Z_[int(np.argmin(abs(q0 - x))), int(np.argmin(abs(q1 - y)))]); q0, q1 = X[:, 0], Y[0]; mk = [hamur_mal('h_c%d' % i, c, .45, 5., w=.03) for i, c in enumerate([srgb(v) for v in ((.92, .28, .36), (.98, .96, .90), (.62, .30, .72), (.98, .80, .20))])]; my = hamur_mal('h_sap', srgb((.30, .62, .25)), .5, 5., w=.03)
        for i, (x, y, b) in enumerate(((-1.05, .55, .30), (1.12, .35, .36), (-.72, 1.25, .40), (1.75, 1.0, .46), (-1.8, .9, .42), (.72, 1.6, .5), (-1.35, -.45, .20), (1.35, -.55, .20))):
            z = zf(x, y); boru('sap', np.array([[x, y, z - .05], [x + .02, y, z + b * .5], [x + .01, y - .02, z + b]]), .026, 12, my); c = np.array([x + .01, y - .05, z + b])
            for j in range(6): f = j / 6 * 2 * np.pi; o = ico(3, 80 + j, .05, (1, .45, .8)); o.scale = (.075,) * 3; o.location = c + np.array([.085 * np.cos(f), 0, .085 * np.sin(f)]); o.rotation_euler = (0, -f, 0); o.data.materials.append(mk[i % 3])
            o = ico(3, 90, .05); o.scale = (.052,) * 3; o.location = c + np.array([0, -.03, 0]); o.data.materials.append(mk[3])
        for i in range(26): x, y = R.uniform(-2.2, 2.2), R.uniform(-1.6, 1.8); (np.hypot(x, y) > .55) and (lambda o: (setattr(o, 'location', (x, y, zf(x, y) + .008)), setattr(o, 'scale', (R.uniform(.018, .042),) * 3), o.data.materials.append(mk[i % 4])))(ico(3, i, .16, (1, 1, .6)))
class Vitray(Halka):
    ad = 'vitray'; ornek = 40
    def ayar(s): return dict(bounces=(4, 2, 3, 3))
    def parcala(s, g, o, sc, pal, ka=.045):
        """Kurşunla bölünmüş cam parçaları: (renk, kurşun maskesi)"""
        e = g.voronoi(o, sc, 'DISTANCE_TO_EDGE'); r = g.voronoi(o, sc, 'F1', out='Color').xyz()[0]; c = g.ramp(r, [(i / len(pal), srgb(p)) for i, p in enumerate(pal)], 'CONSTANT'); dl = g.noise(g.vmath('MULTIPLY', o, (sc * 1.2, sc * 4., sc * 1.2)), 1., 4, .6, 1.5); c = g.scale(c, dl * .9 + .55); return c, e.ss(ka, ka * .55)
    def filiz_yap(s, ad):
        f = Filiz(ad); m, g = material(ad + '_v'); t = taban(g); c, k = s.parcala(g, t['o'], 1 / 118., [(.22, .82, .55), (.12, .70, .46), (.46, .94, .66), (.16, .78, .58), (.30, .88, .50)]); c2, _ = s.parcala(g, t['o'], 1 / 118., [(.05, .76, .74), (.10, .62, .80), (.05, .85, .70)]); c = g.mix(c, c2, (t['turkuaz'] + t['eldiven']).clamp()); fc = g.node('ShaderNodeLayerWeight', {'Blend': .4}, out='Facing'); c = g.mix(c, srgb((.93, 1., .82)), t['damar']); ks = k.max(t['murekkep']).max(t['golge'] * 0.); ks = ks * (1. - t['damar']); gl = g.addsh(g.emit(c, (1. - fc) * 1.15 + .35), g.node('ShaderNodeBsdfGlossy', {'Color': (.16, .17, .18), 'Roughness': .06, 'Normal': g.bump(g.noise(t['o'], .03, 3), .25, .01)})); g.out(g.mixsh(gl, g.principled(Base_Color=(.018, .019, .022), Metallic=.6, Roughness=.38, Normal=g.bump(ks, .6, .004)), ks))
        mb, g = material(ad + '_vb'); o = g.attr('o'); c, k = s.parcala(g, o, 1 / 95., [(.10, .06, .20), (.05, .08, .22), (.16, .05, .18), (.03, .04, .10)], .05); g.out(g.mixsh(g.addsh(g.emit(c, .55), g.node('ShaderNodeBsdfGlossy', {'Color': (.30, .30, .34), 'Roughness': .05})), g.principled(Base_Color=(.02, .021, .024), Metallic=.7, Roughness=.32), k)); mk, g = material(ad + '_vk'); g.out(g.mixsh(g.transp(), g.principled(Base_Color=(.012, .012, .014), Metallic=.5, Roughness=.4), g.node('ShaderNodeNewGeometry', out='Backfacing'))); return f.govde(m, mb, dict(kg=mk, kb=mk))
    def dekor(s):
        S = s.sahne; W, g = world(S); g.out(g.node('ShaderNodeBackground', {0: (.20, .16, .30), 1: .25}), kind='ShaderNodeOutputWorld'); isik('AREA', (-2.6, -3., 3.), (0, 0, .5), 50, 1.6, (1., .9, .8)); isik('AREA', (2.6, -2.6, 1.6), (0, 0, .5), 26, 1.4, (.8, .85, 1.))
        def desen(g, x, z):
            """Güneş patlaması: halka halka dilimlenmiş cam"""
            r = (x * x + z * z).sqrt(); a = g.node('ShaderNodeMath', {0: z, 1: x}, operation='ARCTAN2') / 6.28318 + .5; hal = (r / .34 + (a * 48.).sin() * .0).floor(); dil = 14. + hal * 4.; ap = a * dil + hal * .5; u = ap.fract(); v = (r / .34).fract(); h = g.node('ShaderNodeTexWhiteNoise', {0: g.vec(ap.floor(), hal, 3.)}, out='Color').xyz(); pal = [(.98, .78, .22), (.96, .50, .14), (.86, .16, .20), (.62, .12, .42), (.22, .20, .66), (.12, .42, .80), (.10, .66, .74)]; c = g.ramp((hal / 10. + h[0] * .20 - .06).clamp(), [(i / 7, srgb(p)) for i, p in enumerate(pal)], 'CONSTANT'); ku = ((u - .5).abs() * -1. + .5) * r * 6.28 / dil; kv = ((v - .5).abs() * -1. + .5) * .34; yay_ = ((u - .5) * (u - .5) * 1.8 + v - .52).abs() * .34; k = ku.min(kv).min(yay_).ss(.019, .012); c2 = g.ramp((hal / 10. + h[1] * .30).clamp(), [(i / 7, srgb(p)) for i, p in enumerate(pal[::-1])], 'CONSTANT'); c = g.mix(c, c2, ((u - .5) * (u - .5) * 1.8 + v).gt(.52)); return c, k, r
        m, g = material('pencere'); o = g.coord('Object'); x, y, z = o.xyz(); c, k, r = desen(g, x, z - .54); dl = g.noise(g.vmath('MULTIPLY', o, (3., 3., 9.)), 2., 5, .6, 1.2); c = g.scale(c, dl * 1.1 + .45); g.out(g.mixsh(g.emit(c, r.ss(3.4, 0.) * 2.6 + .55), g.principled(Base_Color=(.02, .02, .024), Metallic=.6, Roughness=.4), k)); q = np.linspace(-6, 6, 2); X, Z_ = np.meshgrid(q, np.linspace(-.02, 6, 2), indexing='ij'); izgara('pencere', X, 0 * X + 1.7, Z_, m)
        m, g = material('zemin_v'); o = g.coord('Object'); x, y, z = o.xyz(); c, k, r = desen(g, x * .9, (y - 1.7) * .55); d = (1.7 - y); c = g.mix(c, (.02, .02, .03), k); n = g.noise(o, 4., 6, .65); tas = ((x / .7).fract() - .5).abs().ss(.488, .497).max(((y / .7).fract() - .5).abs().ss(.488, .497)); g.out(g.addsh(g.principled(Base_Color=g.mix((.10, .095, .11), (.17, .16, .18), n), Roughness=.16, Normal=g.bump(n * .2 - tas, .25, .01)), g.emit(c, d.ss(3.6, .2) * .42 * (1. - tas * .8)))); X, Y = np.meshgrid(q, np.linspace(-5, 1.7, 2), indexing='ij'); izgara('zemin', X, Y, 0 * X, m)
class Teknik(Halka):
    ad = 'teknik'; ornek = 20
    def ayar(s): return dict(bounces=(2, 1, 1, 1))
    def kamera(s, k): p, h, l, f, a = K.kamera(k); return p, h, l, f, a * .16
    MAVI, AK = srgb((.055, .20, .46)), (.86, .93, 1.)
    def filiz_yap(s, ad):
        f = Filiz(ad); m, g = material(ad + '_t'); t = taban(g); I, ny, nz = cizgi_isik(g); y = t['y']; x = t['x']; fw = 1.; kes = ((y / 46.).fract() - .5).abs().ss(.468, .486) * (1. - t['yaprak']); tr = (((x + y * .9) / 13.).fract() - .5).abs().ss(.33, .42) * I.ss(.62, .30) * (1. - t['yaprak'] * .5); tr2 = (((x - y * .9) / 13.).fract() - .5).abs().ss(.36, .43) * I.ss(.22, -.05); c = g.mix(s.MAVI, srgb((.09, .29, .58)), I.ss(-.2, .9)); c = g.mix(c, s.AK, kes * .42); c = g.mix(c, s.AK, (tr * .50).max(tr2 * .55)); c = g.mix(c, srgb((.30, .92, .72)), t['turkuaz'] * .55); c = g.mix(c, s.AK, t['damar'].max(t['murekkep'])); g.out(g.emit(c, 1.))
        mb, g = material(ad + '_tb'); I, ny, nz = cizgi_isik(g); o = g.attr('o'); x, y, z = o.xyz(); tr = (((x - y) / 9.).fract() - .5).abs().ss(.30, .40); u = g.attr('K', 'Fac'); kes = ((u * 13.).fract() - .5).abs().ss(.44, .475); c = g.mix((.004, .012, .035), g.mix((.004, .012, .035), s.AK, .55), tr * I.ss(.45, .95)); c = g.mix(c, s.AK, kes * .6); g.out(g.emit(c, 1.)); kk = kontur_malzeme(ad + '_tk', srgb((.95, .98, 1.)), 1.); [n for n in kk.node_tree.nodes if n.type == 'OUTPUT_AOV' and kk.node_tree.nodes.remove(n)]; return f.govde(m, mb, dict(kg=kk, kb=kk))
    def dekor(s):
        S = s.sahne; W, g = world(S); g.out(g.node('ShaderNodeBackground', {0: s.MAVI, 1: 1.}), kind='ShaderNodeOutputWorld'); mc, g = material('cizgi'); g.out(g.emit(s.AK, 1.)); mn, g = material('cizgi_n'); g.out(g.emit(srgb((.30, .95, .70)), 1.)); mr, g = material('cizgi_k'); g.out(g.emit(srgb((1., .52, .42)), 1.))
        def kagit(ad, dik):
            m, g = material(ad); o = g.coord('Object'); x, y, z = o.xyz(); v = z if dik else y; ci = lambda q, p, w: ((q / p + 500.).fract() - .5).abs().ss(.5 - w / p, .5 - w / p * .4); k = ci(x, .10, .0022).max(ci(v, .10, .0022)) * .20; b = ci(x, .50, .0045).max(ci(v, .50, .0045)) * .42; lf = g.noise(o, 14., 6, .7); c = g.mix(g.mix(s.MAVI, srgb((.035, .15, .38)), lf), s.AK, k.max(b) * (1. if dik else .8)); g.out(g.emit(c, 1.)); return m
        q = np.linspace(-7, 7, 2); X, Z_ = np.meshgrid(q, np.linspace(0, 6, 2), indexing='ij'); izgara('duvar', X, 0 * X + 1.35, Z_, kagit('kag1', True)); X, Y = np.meshgrid(q, np.linspace(-5, 1.35, 2), indexing='ij'); izgara('yer', X, Y, 0 * X, kagit('kag2', False)); r = .0035
        def cz(P, m=mc, r=r): boru('cz', np.array(P, float), r, 6, m)
        def ok(p, d, m=mc): p, d = np.array(p, float), np.array(d, float) * .05; n = np.array([-d[2], 0, d[0]]) * .28; ag('ok', np.stack([p, p - d + n, p - d - n]), np.array([[0, 1, 2]]), m, False)
        def yazi(t, x, z, b, y=.18, m=mc):
            c = bpy.data.curves.new('y', 'FONT'); c.body = t; c.size = b; c.align_x = 'CENTER'; o = bpy.data.objects.new('y', c); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (np.pi / 2, 0, 0); c.materials.append(m); return o
        y = .18; cz([(-.62, y, 0), (-.62, y, 1.012)]); ok((-.62, y, 1.012), (0, 0, 1)); ok((-.62, y, 0), (0, 0, -1)); cz([(-.70, y, 1.012), (-.05, y, 1.012)], r=.0022); o = yazi('BOY  1148', -.655, .5, .058); o.rotation_euler = (np.pi / 2, -np.pi / 2, 0)
        cz([(-.252, y, .80), (.264, y, .80)], mr); ok((.264, y, .80), (1, 0, 0), mr); ok((-.252, y, .80), (-1, 0, 0), mr); [cz([(x, y, .36), (x, y, .83)], mr, .0022) for x in (-.252, .264)]; yazi('BIYIK  583', .42, .79, .052, y, mr)
        for x0, sg in ((-.215, -1), (.225, 1)):                    # kıvrımların sarmal kurgusu
            a = np.linspace(0, 6 * np.pi, 160); q = .012 * np.exp(.135 * a); cz(np.stack([x0 + sg * q * np.cos(a), 0 * a - .20, .42 + q * np.sin(a)], 1), mn, .0022); [cz(np.stack([x0 + R_ * np.cos(b), 0 * b + .17, .42 + R_ * np.sin(b)], 1), mc, .0018) for R_ in (.10, .16) for b in [np.linspace(0, 2 * np.pi, 70)]]
        for i in range(17): cz([(.004, y, -.0 + i * .072), (.004, y, .045 + i * .072)], mn, .0024)
        yazi('BIYIKLI FİLİZ', -.90, 1.105, .074, .6); yazi('ölçek 1:1  ·  ciddiyet %100', -.965, 1.012, .036, .6); yazi('R 48', .44, .50, .05); cz([(.40, y, .50), (.27, y, .45)]); yazi('HAPŞU AÇISI  42°', .90, .035, .058, .4, mr); a = np.linspace(0, .733, 30); cz(np.stack([.62 + .42 * np.cos(a), 0 * a + .4, .10 + .42 * np.sin(a)], 1), mr); cz([(.62, .4, .10), (1.10, .4, .10)], mr); cz([(.62, .4, .10), (.98, .4, .424)], mr)
        cz([(-1.62, 1.3, .12), (1.62, 1.3, .12), (1.62, 1.3, 1.62), (-1.62, 1.3, 1.62), (-1.62, 1.3, .12)], r=.006)
