"""EV: sabah güneşinde pencere önü, toprak saksı. Filiz onaylı çizgi film görünümünde, dünya gerçekçi."""
from evren import *; from nodes import *; from cel import *
R = np.random.default_rng(7)
def gur(x, y, seed=0, o=5, k=.5):
    s = 0; a = 1; t = 0
    for i in range(o):
        r = np.random.default_rng(seed + i).random((128, 128)); u, v = x * 2 ** i + 13.7 * i, y * 2 ** i + 5.3 * i; a0, b0 = np.floor(u).astype(int), np.floor(v).astype(int); p, q = u - a0, v - b0; p, q = p * p * (3 - 2 * p), q * q * (3 - 2 * q); g = lambda i_, j: r[i_ % 128, j % 128]
        s = s + a * ((g(a0, b0) * (1 - p) + g(a0 + 1, b0) * p) * (1 - q) + (g(a0, b0 + 1) * (1 - p) + g(a0 + 1, b0 + 1) * p) * q); t += a; a *= k
    return s / t
def ornekle(ad, P, S, objs, E_=None, seed=0):
    """Geometry Nodes ile saçma: P konum, S ölçek, E_ euler"""
    col = bpy.data.collections.new(ad)
    for i, o in enumerate(objs):
        for c in list(o.users_collection): c.objects.unlink(o)
        o.name = f'{ad}_{i:03d}'; col.objects.link(o)
    n = len(P); rg = np.random.default_rng(seed); E_ = rg.random((n, 3)) * 6.28 if E_ is None else E_; o = ag(ad + '_n', P, np.zeros((0, 3), int), None, False, dict(rot=E_, scl=np.repeat(np.asarray(S)[:, None], 3, 1) if np.ndim(S) == 1 else S, pk=rg.integers(0, len(objs), n)))
    ng = bpy.data.node_groups.new(ad, 'GeometryNodeTree'); ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = ng.nodes, ng.links; gi, go, mp, ip, ci = (N.new(q) for q in ('NodeGroupInput', 'NodeGroupOutput', 'GeometryNodeMeshToPoints', 'GeometryNodeInstanceOnPoints', 'GeometryNodeCollectionInfo'))
    ci.inputs[0].default_value = col; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    def na(q, t): a = N.new('GeometryNodeInputNamedAttribute'); a.data_type = t; a.inputs[0].default_value = q; return a.outputs[0]
    e = N.new('FunctionNodeEulerToRotation'); L.new(na('rot', 'FLOAT_VECTOR'), e.inputs[0]); L.new(gi.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], ip.inputs['Points']); L.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True; L.new(na('pk', 'FLOAT'), ip.inputs['Instance Index']); L.new(e.outputs[0], ip.inputs['Rotation']); L.new(na('scl', 'FLOAT_VECTOR'), ip.inputs['Scale']); L.new(ip.outputs[0], go.inputs[0]); o.modifiers.new('gn', 'NODES').node_group = ng; return o
def ico(sub, tohum, puruz, bas=(1, 1, 1)):
    import bmesh
    me = bpy.data.meshes.new('i'); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); rg = np.random.default_rng(tohum); W = rg.normal(size=(5, 3)) * 2.2; ph = rg.random(5) * 6.28
    for v in b.verts: d = sum(np.sin(W[i] @ np.array(v.co) + ph[i]) for i in range(5)) / 5; v.co = Vector(np.array(v.co) * np.array(bas) * (1 + puruz * d * 1.8))
    b.to_mesh(me); b.free(); me.shade_smooth(); o = bpy.data.objects.new('i', me); bpy.context.scene.collection.objects.link(o); return o
def tohum_yap(mat_tuy, mat_cek, boy=.20, ad='tohum', kil=64, r=.00055):
    """Karahindiba tohumu: uç (0,0,0), sap yukarı, tepede şemsiye. Tek nesne döner (boş + çocuklar)."""
    e = bpy.data.objects.new(ad, None); bpy.context.scene.collection.objects.link(e); V_, F_ = [], []; n = 0; rg = np.random.default_rng(3); hs = boy * .60
    def tup(P, rr, m):
        nonlocal n; v, f = boru('', P, rr, m, ag_=False); V_.append(v); F_.append(f + n); n += len(v)
    z = np.linspace(boy * .13, hs, 14); tup(np.stack([.0045 * np.sin(z / boy * 5), 0 * z, z], 1), np.linspace(r * 2.6, r * 1.7, 14), 8)
    for i in range(kil):
        a = i * 2.39996; el = .10 + .75 * rg.random() ** .8; L = boy * (.40 + .06 * rg.random()); u = np.linspace(0, 1, 12); q = u * L; kv = .10 * L * u ** 2; d = np.stack([np.cos(a) * np.cos(el) * q, np.sin(a) * np.cos(el) * q, hs + np.sin(el) * q + kv * .4], 1); tup(d, r * (1 - .55 * u), 5)
        for j in range(12):
            w = .22 + .78 * j / 12; c = np.array([np.interp(w, u, d[:, m]) for m in range(3)]); b = a + (1 if j % 2 else -1) * .9; l2 = L * .13 * (1.15 - w * .6); tup(np.stack([c, c + np.array([np.cos(b) * np.cos(el), np.sin(b) * np.cos(el), np.sin(el) + .15]) * l2]), r * .42, 3)
    o = ag(ad + '_tuy', np.concatenate(V_), np.concatenate(F_), mat_tuy); o.parent = e; u = np.linspace(0, 1, 18); g = donel(ad + '_cek', np.stack([boy * .034 * np.sin(np.pi * u ** .75) ** .8 * (1 - .25 * u) + 1e-5, u * boy * .15], 1), 14, mat_cek); g.parent = e; e.rotation_mode = 'XYZ'; return e
def tohum_mal():
    m, g = material('tuy'); g.out(g.addsh(g.node('ShaderNodeBsdfTranslucent', {'Color': (.95, .93, .88)}), g.mixsh(g.node('ShaderNodeBsdfDiffuse', {'Color': (.5, .5, .48)}), g.node('ShaderNodeBsdfGlossy', {'Color': (.9, .9, .9), 'Roughness': .3}), .35))); c, g = material('cekirdek'); o = g.coord('Object'); g.out(g.principled(Base_Color=g.mix((.16, .075, .03), (.36, .20, .09), g.noise(g.vmath('MULTIPLY', o, (400, 400, 60)), 1.)), Roughness=.45)); return m, c
def saksi_mal():
    m, g = material('saksi'); o = g.coord('Object'); n = g.noise(o, 3., 6, .6); f = g.noise(o, 38., 5, .65); kir = g.noise(o, 1.4, 4, .6); c = g.mix((.42, .125, .055), (.60, .215, .105), n.ss(.3, .7)); c = g.mix(c, (.72, .56, .45), kir.ss(.50, .74) * .55); c = g.mix(c, (.22, .075, .04), f.ss(.60, .75) * .5); g.out(g.principled(Base_Color=c, Roughness=.82, Normal=g.bump(f + n * .6, .35, .02))); return m
class Bu(Evren):
    ad = 'ev'; ornek = 56
    def ayar(s): return dict(bounces=(6, 3, 3, 4))
    def kur(s):
        S = s.sahne; W, g = world(S); g.out(g.node('ShaderNodeBackground', {0: (.55, .70, .92), 1: .55}), kind='ShaderNodeOutputWorld')
        isik('SUN', (3.2, 5.2, 4.1), (0, 0, .3), 9.5, .014, (1., .80, .56)); isik('AREA', (-3.2, -3.4, 3.2), (0, 0, .5), 34, 3.2, (.86, .93, 1.)); isik('AREA', (1.5, 5.6, 2.2), (0, 0, .6), 120, 3., (1., .93, .82), size_y=2.6)
        m, mb = cel_malzeme(.86, .10, .26); s.f = Filiz().govde(m, mb, konturlar()); s.P = Parlama(s.f); s.mat = m
        s.yay = yay_coz(K.boy_yol, -.6, 30.2)
        # saksı
        rs = 1.06; pr = [(rs - .10, -.02), (rs - .03, .10), (rs + .01, .155), (rs + .05, .165), (rs + .115, .15), (rs + .135, .11), (rs + .13, -.10), (rs + .115, -.15), (rs + .06, -.17), (rs + .03, -.20), (rs - .02, -.6), (rs - .16, -1.35), (rs - .20, -1.40), (0, -1.40)]; u = np.linspace(0, len(pr) - 1, 150); p = np.array(pr); q = np.stack([np.interp(u, range(len(pr)), p[:, i]) for i in (0, 1)], 1)
        for _ in range(3): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        donel('saksi', q, 200, saksi_mal())
        # toprak
        mt, g = material('toprak'); o = g.coord('Object'); n = g.noise(o, 9, 8, .7); n2 = g.noise(o, 60, 4, .7); g.out(g.principled(Base_Color=g.mix((.022, .011, .006), (.085, .046, .026), n * .6 + n2 * .4), Roughness=.93, Normal=g.bump(n + n2 * .5, .8, .02)))
        x = np.linspace(-1.06, 1.06, 300); X, Y = np.meshgrid(x, x, indexing='ij'); r = np.hypot(X, Y); s.zem = lambda X, Y: (gur(X * 3.1 + 9, Y * 3.1 + 4, 1, 5, .55) - .5) * .11 * np.clip((np.hypot(X, Y) - .16) / .4, .22, 1) + (gur(X * 19 + 9, Y * 19 + 4, 5, 3) - .5) * .026 - .012; Zt = s.zem(X, Y); Zt = Zt - np.clip(r - 1.0, 0, 1) * 1.5; izgara('toprak', X, Y, Zt, mt)
        kr = [ico(3, i, .34) for i in range(7)]; [o.data.materials.append(mt) for o in kr]; n = 9000; a = R.random(n) * 6.283; rr = np.sqrt(R.random(n)) * 1.0; P = np.stack([np.cos(a) * rr, np.sin(a) * rr, 0 * a], 1); P[:, 2] = s.zem(P[:, 0], P[:, 1]) + .002; ornekle('kirinti', P, .0045 + .019 * R.random(n) ** 3.2, kr)
        mp, g = material('perlit'); g.out(g.principled(Base_Color=(.80, .78, .73), Roughness=.9, Normal=g.bump(g.noise(g.coord('Object'), 5, 4), .5, .1))); pl = [ico(3, 30 + i, .26) for i in range(3)]; [o.data.materials.append(mp) for o in pl]; n = 110; a = R.random(n) * 6.283; rr = .2 + .78 * np.sqrt(R.random(n)); P = np.stack([np.cos(a) * rr, np.sin(a) * rr, 0 * a], 1); P[:, 2] = s.zem(P[:, 0], P[:, 1]) + .004; ornekle('perlit', P, .006 + .011 * R.random(n), pl)
        # pencere: mermer eşik, ahşap doğrama, dışarısı
        me_, g = material('esik'); o = g.coord('Object'); d = g.noise(o, .8, 8, .62, .8); g.out(g.principled(Base_Color=g.mix((.80, .77, .71), (.45, .42, .40), (d - .5).abs().ss(.03, .0) * .45), Roughness=.22)); bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1.2, -1.47)); o = bpy.context.object; o.scale = (14, 6.5, .14); o.data.materials.append(me_)
        mw, g = material('dograma'); o = g.coord('Object'); g.out(g.principled(Base_Color=g.mix((.86, .84, .78), (.70, .67, .60), g.noise(g.vmath('MULTIPLY', o, (1, 1, 8)), 3, 5)), Roughness=.42))
        for x, z, a, b in ((-2.75, 1.5, .17, 7), (.95, 1.5, .10, 7), (4.6, 1.5, .17, 7), (0, -1.18, 12, .24), (0, 2.05, 12, .10)): bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 3.5, z)); o = bpy.context.object; o.scale = (a, .16, b); o.data.materials.append(mw); o.modifiers.new('p', 'BEVEL').width = .02
        md, g = material('disari'); o = g.coord('Object'); x, y, z = o.xyz(); b = g.voronoi(o, .55, out='Distance'); b2 = g.voronoi(g.vmath('ADD', o, (7, 3, 1)), .95); yes = g.mix((.018, .060, .010), (.16, .28, .030), g.noise(o, .35, 4, .6).ss(.35, .65)); yes = g.mix(yes, (1., .86, .42), b.ss(.42, .10) * .75); yes = g.mix(yes, (.95, .98, .80), b2.ss(.30, .08) * .5); gok = g.scale(g.mix((1., .84, .58), (.50, .76, 1.), z.ss(1.6, 4.2)), 1.45); c = g.mix(yes, gok, (z + g.noise(o, .5, 3) * 3.4).ss(2.2, 4.6)); g.out(g.emit(c, 1.35)); X, Z_ = np.meshgrid(np.linspace(-22, 22, 2), np.linspace(-9, 16, 2), indexing='ij'); o = izgara('disari', X, 0 * X + 15, Z_, md); o.visible_shadow = False; o.visible_diffuse = False
        # sulama kabı (bulanık arka plan) ve ikinci saksı
        mk, g = material('emaye'); g.out(g.principled(Base_Color=(.055, .19, .26), Roughness=.2, Coat_Weight=.6)); donel('kova', [(0, -1.4), (.62, -1.4), (.66, -1.3), (.60, .15), (.63, .2), (.60, .22), (.55, .1), (.55, -1.2)], 64, mk).location = (-2.3, 1.75, 0); a = np.linspace(0, 1, 40); boru('emzik', np.stack([-1.75 + 1.05 * a, 1.55 - .25 * a, -.95 + 1.45 * a], 1), .10 - .045 * a, 20, mk); boru('kulp', np.stack([-2.95 - .45 * np.sin(np.pi * a), 1.8 + 0 * a, -.95 + 1.05 * a], 1), .045, 14, mk)
        o2 = donel('saksi2', q * .62 + [0, -.53], 100, bpy.data.materials['saksi']); o2.location = (2.55, 1.5, 0); ml, g = material('yaprak2'); g.out(g.addsh(g.principled(Base_Color=(.05, .16, .035), Roughness=.45), g.node('ShaderNodeBsdfTranslucent', {'Color': (.16, .30, .04)})))
        for i in range(17):
            a0 = i * 2.4; L = .75 + .55 * R.random(); u = np.linspace(0, 1, 16); w = np.linspace(-1, 1, 5); U, W_ = np.meshgrid(u, w, indexing='ij'); eg = .25 + .75 * (i / 17); rr = L * np.sin(U * eg * 1.7) / 1.4; zz = L * (U - .42 * eg * U ** 2 * 1.5); yn = .10 * np.sin(np.pi * U ** .8) * W_; izgara('y', 2.55 + np.cos(a0) * rr - np.sin(a0) * yn, 1.5 + np.sin(a0) * rr + np.cos(a0) * yn, -.45 + zz + abs(W_) * .02, ml)
        s.t = tohum_yap(*tohum_mal()); mo, g = material('toz'); g.out(g.emit((1., .86, .6), 3.)); s.toz = ico(1, 0, 0); s.toz.data.materials.append(mo); n = 170; s.tp = np.stack([R.uniform(-1.9, 1.9, n), R.uniform(-2.2, 2.2, n), R.uniform(-.1, 1.9, n)], 1); s.tf = R.random((n, 3)) * 6.28; s.to = ornekle('toz', s.tp, .0013 + .0022 * R.random(n) ** 2, [s.toz]); s.to.visible_shadow = False
        s.bebek = None
    def bebek_kur(s):
        s.fb = Filiz('B').govde(*[m for m in cel_malzeme(.86, .10, .26)], konturlar()); s.Pb = Parlama(s.fb); s.fb_mat = s.fb.g.data.materials[0]
    def tohum_koy(s, k):
        p, (ex, ez), dn = K.tohum_ev(k); gor = 1.
        if 120 <= k < 700: gor = 0.
        elif 45 < k < 120 or 738 <= k < 790:
            v = s.f.dunya('ust', K.KONMA * BOYPX); p = np.array([v.x, v.z, -v.y]); ex += float(K.toplam(k)[0]) * .8
        if k >= 798:                                             # elinde: avcunun ucuna bağlı; dikilince toprağa girer
            v = s.f.dunya('dirsek_sag', EL[1] + Vector((8, -18, 8))); hed = np.array([v.x, v.z, -v.y]); yer = np.array([K.BEBEK['x'], -.03, K.BEBEK['z']]); w = K.us(796, 799, k); p = p * (1 - w) + hed * w; w2 = K.us(818, 824, k); p = p * (1 - w2) + yer * w2; ex, ez = .3 * (1 - w2), -.35 * (1 - w2) + .06 * w2
        if k > 826: p = p + np.array([0, -.05 * K.ss(826, 832, k) - .4 * K.ss(832, 836, k), 0])
        s.t.location = bl(p); s.t.rotation_euler = (ex, ez, dn); s.t.scale = (gor or 1e-4,) * 3
        for a in ('location', 'rotation_euler', 'scale'): s.t.keyframe_insert(a, frame=k)
    def anahtar(s, k):
        s.filiz_koy(s.f, k); bpy.context.view_layer.update(); s.tohum_koy(k)
        for m in {s.mat}: s.deger(m, 'yuz', YUZLER.index(K.yuz(k)), k)
        if s.bebek or k >= 834 or max(s.hep) >= 834:
            if s.bebek is None: s.bebek_kur(); s.bebek = 1
            b = K.bebek(k); c = K.BEBEK; bo = c['boy']; o = s.fb; o.koy(k, 0, 0, 0, -.42 * K.ss(858, 862, k) * 0 - .28, b['p']); o.ob.scale = o.ob.scale * bo; o.ob.location = (c['x'], -c['z'], b['y'] * bo * 1.0 + .0); [o.ob.keyframe_insert(a, frame=k) for a in ('scale', 'location')]; s.deger(s.fb_mat, 'yuz', YUZLER.index(b['yuz']), k)
    def dogrula(s):
        super().dogrula()
        for m in [s.mat] + ([s.fb_mat] if s.bebek else []): dogrusal(m.node_tree, sabit=True)
    def kare(s, k):
        s.P.guncelle(s.cam); t = k / 30; P = s.tp + np.stack([.05 * np.sin(t * .5 + s.tf[:, 0]) + .012 * t, .05 * np.sin(t * .37 + s.tf[:, 1]), .04 * np.sin(t * .6 + s.tf[:, 2]) - .008 * t], 1)
        for T in (120, 690, 870):                                 # hapşırık tozu savurur
            u = (k - T) / 30
            if u > 0: d = P - np.array([0, 0, .45]); r = np.linalg.norm(d, axis=1)[:, None]; P = P + d / r * .9 * (1 - np.exp(-3 * u)) / (1 + r * r)
        s.to.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); s.to.data.update_tag()
        if s.bebek: s.Pb.guncelle(s.cam)
