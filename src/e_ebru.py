"""EBRU: parlak boya denizi. Yüzey dokusu ebru2d'den gelir; Filiz boyanın içinden çıkar, kayar, döner."""
from evren import *; from nodes import *; from cel import *; from e_karagoz import kare_resmi; from e_ev import ico, tohum_yap
def boyali(ad='boyali'):
    """Sır altı ebru desenli porselen Filiz"""
    m, g = material(ad); t = taban(g); im = resim('desen.png', False); x, y, z = t['o'].xyz(); q = g.raw('ShaderNodeTexImage', {0: g.vec((x + z * .65) / 760. + .5, (y + z * .25) / 760. + .1, 0)}, interpolation='Cubic', extension='REPEAT', image=im); c = V(g.nt, q.outputs[0]); c = g.mix(c, srgb((.25, .88, .62)), .30 + .55 * (z.ss(40., 95.) * y.ss(330., 440.) * y.lt(655.))); c = g.mix(c, srgb((.12, .82, .76)), t['turkuaz'] * .75); c = g.mix(c, srgb((.10, .80, .76)), t['eldiven']); c = g.mix(c, srgb((.90, 1., .92)), t['damar']); c = g.mix(c, (.006, .009, .010), t['murekkep']); g.out(g.principled(Base_Color=c, Roughness=.10, Coat_Weight=1., Coat_Roughness=.03, Subsurface_Weight=.12, Subsurface_Scale=.02, Specular_IOR_Level=.5))
    mb, g = material(ad + '_b'); o = g.attr('o'); n = (g.noise(g.vmath('MULTIPLY', o, (.012, .03, .012)), 1.6, 3, .55, 2.4) * 9.).fract(); c = g.mix((.006, .008, .012), (.030, .075, .16), (n - .5).abs().ss(.40, .49)); g.out(g.principled(Base_Color=c, Roughness=.07, Coat_Weight=1., Coat_Roughness=.02)); return m, mb
class Bu(Evren):
    ad = 'ebru'; ornek = 40
    def ayar(s): return dict(bounces=(5, 2, 4, 2))
    def kur(s):
        S = s.sahne; W, g = world(S); gen = g.coord('Generated'); x, y, z = gen.xyz(); c = g.mix(g.mix((.62, .74, .70), (.10, .34, .42), z.ss(.0, .20)), (.020, .050, .13), z.ss(.10, .60)); g.out(g.node('ShaderNodeBackground', {0: c, 1: .50}), kind='ShaderNodeOutputWorld')
        isik('AREA', (-3.2, 2.2, 4.6), (0, 0, .2), 760, 2.0, (1., .93, .82)); isik('AREA', (3.8, -2.2, 2.8), (0, 0, .4), 190, 1.6, (.75, .86, 1.)); isik('AREA', (0, 6.5, 3.4), (0, 0, .6), 330, 5., (1., .80, .56), size_y=1.)
        s.m, g = material('boya'); o = g.coord('Object'); x, y, z = o.xyz(); gy = g.raw('ShaderNodeTexImage', {0: g.vec((x + 2.2) / 4.4, (y + 2.2) / 4.4, 0)}, interpolation='Cubic', extension='EXTEND'); uz = g.raw('ShaderNodeTexImage', {0: g.vec((x + 9) / 18., (y + 9) / 18., 0)}, interpolation='Linear', extension='MIRROR'); s.ny, s.nu = gy, uz; ic = (1. - x.abs().ss(2.1, 2.19)) * (1. - y.abs().ss(2.1, 2.19)); c = g.mix(V(g.nt, uz.outputs[0]), V(g.nt, gy.outputs[0]), ic); em = g.val(0., 'isima'); ds = g.val(1., 'dalgali'); n = g.noise(o, 1.3, 3, .5, w=g.val(0., 'zaman')); g.out(g.mixsh(g.principled(Base_Color=g.mix(c, g.scale(g.vmath('MULTIPLY', c, c), 1.15), .35), Roughness=.09, Coat_Weight=.35, Coat_Roughness=.02, Normal=g.bump(n, .10, .10)), g.emit(c, 1.25), em))
        q = np.concatenate([-2.4 - np.geomspace(.05, 40, 24)[::-1], np.linspace(-2.4, 2.4, 420), 2.4 + np.geomspace(.05, 40, 24)]); s.X, s.Y = np.meshgrid(q, q, indexing='ij'); s.yz = izgara('yuzey', s.X, s.Y, 0 * s.X, s.m)
        m, mb = boyali(); s.f = Filiz().govde(m, mb); s.mat = m; s.yay = yay_coz(lambda t: K.yol(min(t * 30, 479.99))[:3] + (K.yol(min(t * 30, 479.99))[3],), 12.1, 16.4)
        # ipe asılı ebru kâğıtları ve kâğıt kayıklar
        me_, g = material('kagit'); uv = g.attr('uvk'); im = bpy.data.images.load(KOK + '/cache/ebru/u_0360.jpg'); q = g.raw('ShaderNodeTexImage', {0: uv}, extension='MIRROR', image=im); c = V(g.nt, q.outputs[0]); g.out(g.addsh(g.principled(Base_Color=g.scale(c, .75), Roughness=.6), g.node('ShaderNodeBsdfTranslucent', {'Color': g.scale(c, .35)}))); r = np.random.default_rng(8); s.kag = []
        mi, g = material('ip'); g.out(g.principled(Base_Color=(.5, .42, .30), Roughness=.8)); mm, g = material('mandal'); g.out(g.principled(Base_Color=(.62, .40, .20), Roughness=.6))
        for j, (yy, zz, a, b) in enumerate(((3.6, 2.25, -6, 6), (5.4, 2.9, -9, 9))):
            u = np.linspace(a, b, 80); ipz = lambda x: zz - .28 + .28 * (x / b) ** 2; boru('ip', np.stack([u, 0 * u + yy, ipz(u)], 1), .008, 6, mi)
            for i in range(9 if j == 0 else 12):
                x0 = a + .8 + (b - a - 1.6) * i / (8 if j == 0 else 11) + r.uniform(-.1, .1); w, h = .46, .64; U, Vv = np.meshgrid(np.linspace(-1, 1, 14), np.linspace(0, 1, 18), indexing='ij'); X = x0 + U * w; Z_ = ipz(x0) - Vv * h * 2; Y = yy + .07 * np.sin(U * 1.8 + i) * Vv + .03 * np.sin(Vv * 5 + i); cu, cv = r.random(2); o = izgara('kagit', X, Y, Z_, me_, dict(uvk=np.stack([cu + U * .26, cv - Vv * .72, 0 * U], -1))); s.kag.append((o, Y.copy(), Vv.copy(), r.random() * 6))
                for d in (-.75, .75): bpy.ops.mesh.primitive_cube_add(size=1, location=(x0 + d * w, yy - .01, ipz(x0) - .02)); q_ = bpy.context.object; q_.scale = (.028, .035, .11); q_.data.materials.append(mm)
        s.kay = []
        for i, (x, y, b, a) in enumerate(((-2.0, 1.5, .34, .5), (2.15, 2.1, .40, -.6), (1.0, 3.1, .30, 1.1), (-3.3, 3.0, .42, 2.6))):
            v = np.array([[-1, 0, .52], [-.55, -.30, .30], [-.55, .30, .30], [.55, -.30, .30], [.55, .30, .30], [1, 0, .52], [-.42, 0, -.06], [.42, 0, -.06], [0, 0, .95], [-.36, -.04, .26], [.36, .04, .26], [0, -.33, .31], [0, .33, .31]], float) * b; F_ = [(0, 1, 6), (0, 6, 2), (1, 11, 6), (11, 3, 7), (6, 11, 7), (2, 6, 12), (12, 7, 4), (6, 7, 12), (3, 5, 7), (4, 7, 5), (8, 9, 10)]; F_ = np.array(F_); vv = v[F_].reshape(-1, 3); uvk = np.stack([vv[:, 0] / b * .06 + r.random(), vv[:, 2] / b * .10 + vv[:, 1] / b * .05 + r.random(), 0 * vv[:, 0]], 1); o = ag('kayik', vv, np.arange(len(vv)).reshape(-1, 3), me_, False, dict(uvk=uvk)); s.kay.append((o, x, y, a, i))
        # sıçrayan damlalar
        s.dam = []; ren = [(24, 44, 92), (18, 146, 156), (214, 62, 48), (236, 172, 58), (244, 236, 216)]
        for i in range(54): mm_, g = material('d%d' % i) if i < 5 else (bpy.data.materials['d%d' % (i % 5)], None); g and g.out(g.principled(Base_Color=srgb(np.array(ren[i]) / 255), Roughness=.06, Coat_Weight=.6)); o = ico(3, 0, 0) if i == 0 else bpy.data.objects.new('dam', s.dam[0][0].data.copy()); (i > 0) and bpy.context.scene.collection.objects.link(o); o.data.materials.clear(); o.data.materials.append(mm_); a = r.random() * 6.283; s.dam.append((o, a, r.uniform(.35, 1.25), r.uniform(1.6, 3.4), r.uniform(.010, .030), r.uniform(0, 3)))
        mw, g = material('t_eb'); g.out(g.principled(Base_Color=(.93, .90, .84), Roughness=.12, Coat_Weight=1.)); mc, g = material('tc_eb'); g.out(g.principled(Base_Color=srgb((.84, .24, .19)), Roughness=.08, Coat_Weight=1.)); s.t = tohum_yap(mw, mc, .19, 'te', 34, .0019)
    def yuk(s, X, Y, k):
        """Boya yüzeyinin yüksekliği"""
        r = np.hypot(X, Y); h = 0 * X
        for T, A, c, L in ((389, .050, 1.15, .30), (401, .022, 1.0, .22), (463, .008, .9, .16), (480, .060, 2.3, .34)):
            t = (k - T) / 30
            if 0 < t < 2.2: h += A * np.exp(-1.7 * t) * np.sin(2 * np.pi * (r - c * t) / L) * np.exp(-((r - c * t) / (.20 + .30 * t)) ** 2) * np.clip(t * 9, 0, 1)
        g = float(K.us(438, 456, k) * (1 - K.us(464, 480, k))); h -= g * .085 * np.exp(-(r / .34) ** 2); h += g * .018 * np.sin(3 * np.arctan2(Y, X) + r * 9 - k * .55) * np.exp(-(r / .8) ** 2) * np.clip(r / .2, 0, 1)
        if 388 < k < 400: h += .10 * np.sin(np.pi * K.cl((k - 387) / 9.)) * np.exp(-((r - .30) / .13) ** 2)
        if 401 <= k < 450:
            for j in range(0, 16, 2):
                x, _, z, _ = K.yol(max(k - j, 401.01)); d = np.hypot(X - x, Y + z); h += .010 * np.exp(-j / 6) * np.sin(d * 34 - j * .8) * np.exp(-(d / .20) ** 2)
        return h
    def anahtar(s, k):
        q = min(k, 479.99) if k < 480 else k; s.filiz_koy(s.f, k) if k < 480 else s.f.koy(k, 0, 0, 0, 4 * np.pi, K.poz_(k), s.yay(min(k / 30, 16.3))); bpy.context.view_layer.update(); s.deger(s.mat, 'yuz', YUZLER.index(K.yuz(k)), k); s.deger(s.m, 'isima', 1 - float(K.ss(364, 388, k)), k); s.deger(s.m, 'zaman', k * .012, k)
        for o, x, y, a, i in s.kay: o.location = (x + .06 * np.sin(k * .02 + i), y, .02 + .02 * np.sin(k * .11 + i * 2)); o.rotation_euler = (.07 * np.sin(k * .09 + i), .06 * np.sin(k * .075 + i * 1.7), a + .1 * np.sin(k * .02)); [o.keyframe_insert(c, frame=k) for c in ('location', 'rotation_euler')]
        for i, (o, a, v, w, b, g) in enumerate(s.dam):
            t = (k - 390 - g) / 30; z = .02 + w * t - 4.6 * t * t; R_ = .24 + v * t; sc = b if t > 0 and z > -.05 else 1e-4; o.location = (np.cos(a) * R_, np.sin(a) * R_, max(z, -.2)) if t > 0 else (0, 0, -.5); o.scale = (sc, sc, sc * 1.25); [o.keyframe_insert(c, frame=k) for c in ('location', 'scale')]
        u = K.ss(446, 462, k); e = 1 - u; p = K.KONMA + np.array([.3 * e, .95 * e, .35 * e]); ex, ez = .3 * np.sin(k * .3) * e, -.35 * e
        if k >= 462: v = s.f.dunya('ust', K.KONMA * BOYPX); p = np.array([v.x, v.z, -v.y]); ex += float(K.toplam(k)[0]) * .8
        if k > 480: q = (k - 480) / 30; p = p + np.array([.2 * q, 1.2 * q, 2.6 * q])
        s.t.location = bl(p); s.t.rotation_euler = (ex, ez, k * .03); s.t.scale = (1. if 446 < k < 482 else 1e-4,) * 3; [s.t.keyframe_insert(c, frame=k) for c in ('location', 'rotation_euler', 'scale')]
    def dogrula(s): super().dogrula(); dogrusal(s.mat.node_tree, sabit=True)
    def kare(s, k):
        for n, a in ((s.ny, 'y'), (s.nu, 'u')): e = n.image; n.image = kare_resmi(f'{KOK}/cache/ebru/{a}_{k:04d}.jpg'); e and bpy.data.images.remove(e)
        co = np.stack([s.X, s.Y, s.yuk(s.X, s.Y, k)], -1).reshape(-1, 3).astype(np.float32); s.yz.data.vertices.foreach_set('co', co.ravel()); s.yz.data.update()
        for o, Y, Vv, f in s.kag:
            c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); c[:, 1] = (Y + .06 * Vv * np.sin(k * .06 + f)).ravel(); o.data.vertices.foreach_set('co', c.ravel()); o.data.update()
