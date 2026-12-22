"""YÜN: örülmüş tepeler, ponpon ağaçlar, ipten sarkan yumak güneş. Işık yumuşak ve sıcak; her şey iplikten."""
from evren import *; from nodes import *; from cel import *; from yunlu import *; from e_ev import ornekle, gur, ico, tohum_yap
R = np.random.default_rng(5)
KREM, MERCAN, HARDAL, GUL, LAC = srgb((.96, .90, .79)), srgb((.90, .42, .34)), srgb((.94, .70, .25)), srgb((.86, .60, .60)), srgb((.20, .27, .45))
def zem(x, y):
    """Örgü tepeler: Filiz'in durduğu yer düz, arkaya doğru yükselen dalgalar"""
    r = np.hypot(x, y); d = np.clip((r - 1.1) / 2., 0, 1); d = d * d * (3 - 2 * d); return d * (.30 * np.sin(x * .9 + .6) * np.cos(y * .7) + .16 * np.clip(y, 0, 9) + .35 * np.exp(-((x - 3.4) ** 2 + (y - 3.8) ** 2) / 2.4) * 2.2 + .5 * np.exp(-((x + 3.6) ** 2 + (y - 5) ** 2) / 4) * 2.4) - .0
def egim(f, x, y, h=.01): return np.stack([-(f(x + h, y) - f(x - h, y)) / (2 * h), -(f(x, y + h) - f(x, y - h)) / (2 * h), np.ones_like(x)], -1)
def euler_cerceve(X, Y, Z):
    """Sütunları X,Y,Z olan dönmelerin Blender XYZ euler açıları"""
    b = np.arcsin(np.clip(-X[:, 2], -1, 1)); return np.stack([np.arctan2(Y[:, 2], Z[:, 2]), b, np.arctan2(X[:, 1], X[:, 0])], 1)
class Bu(Evren):
    ad = 'yun'; ornek = 48
    def ayar(s): return dict(bounces=(5, 3, 2, 3))
    def kur(s):
        S = s.sahne; W, g = world(S); s.dunya = S.world; fon = g.val(1., 'fon'); g.out(g.node('ShaderNodeBackground', {0: (.93, .72, .70), 1: fon * .48}), kind='ShaderNodeOutputWorld')
        s.L = [isik('AREA', (-3.4, -2.6, 4.4), (0, 0, .4), 560, 1.7, (1., .87, .70)), isik('AREA', (3.8, 1.8, 2.6), (0, 0, .6), 260, 1.4, (1., .66, .50)), isik('AREA', (2.6, -4.2, 1.2), (0, 0, .5), 34, 3., (.72, .80, 1.))]; s.E0 = [l.data.energy for l in s.L]
        s.f = YunFiliz(); s.f.ordu(); s.yay = yay_coz(K.boy_yol, 3.8, 8.6); s.mat = s.f.m_yuz
        # ilmekli yer: sıra sıra, desenli
        V0, F0, T0 = ilmek_sablon(11, 9); mz, g = material('iplik_yer'); tw = g.attr('tw'); s_, a, r = tw.xyz(); rk = g.node('ShaderNodeAttribute', out='Vector', attribute_name='renk', attribute_type='INSTANCER'); k = (a + s_ * 6.).sin() * .5 + .5; lf = g.noise(g.vec(s_ * 6., a * .6, 0), 8., 4, .7); c = g.mix(g.scale(rk, .50), rk, k.ss(0, .5)); g.out(g.principled(Base_Color=c, Roughness=.85, Sheen_Weight=.5, Sheen_Roughness=.5, Normal=g.bump(k * .8 + lf * .7, .6, .06)))
        V1 = np.stack([V0[:, 0] * 1.24, V0[:, 1] * 1.08, V0[:, 2]], 1); sab = ag('ilm', V1, F0, mz, True, dict(tw=np.concatenate([T0, 0 * T0[:, :1]], 1)))
        px, py = .072, .062; ix = np.arange(-62, 63); iy = np.arange(-26, 104); IX, IY = np.meshgrid(ix, iy, indexing='ij'); buy = 1 + np.clip(IY - 20, 0, 99) * .012; x = IX * px * buy; y = IY * py * buy; z = zem(x, y); N = egim(zem, x.ravel(), y.ravel()); N /= np.linalg.norm(N, axis=1)[:, None]; yk = np.array([0, 1., 0]) - N * N[:, 1:2]; yk /= np.linalg.norm(yk, axis=1)[:, None]; X_ = np.cross(yk, N); E_ = euler_cerceve(X_, yk, N)
        kol_, sir = IX, IY; b = (sir + 26) % 26; renk = np.tile(np.array(KREM), (*IX.shape, 1)); m = (kol_ + 500) % 12 - 6
        def boya(c, q): renk[q] = c
        boya(MERCAN, (b < 2) | ((b >= 11) & (b < 13))); boya(HARDAL, (b >= 4) & (b < 9) & (abs(m) + abs(b - 6) <= 2.5)); boya(LAC, (b >= 15) & (b < 24) & (abs(abs(m) - (23 - b) * .55) < .8)); boya(MERCAN, (b >= 15) & (b < 18) & (abs(m) < 1.2)); renk = renk * (.92 + .16 * R.random((*IX.shape, 1)))
        o = ornekle('yer', np.stack([x, y, z - .012], -1).reshape(-1, 3), np.stack([px * buy, py * buy * 1.03, px * buy * .8], -1).reshape(-1, 3), [sab], E_, 1); o.data.attributes.new('renk', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', renk.reshape(-1, 3).astype(np.float32).ravel())
        mt, g = material('taban'); g.out(g.principled(Base_Color=(.25, .18, .13), Roughness=1.)); q = np.linspace(-6, 6, 90); X, Y = np.meshgrid(q, np.linspace(-1.7, 9, 90), indexing='ij'); izgara('taban', X * 1.4, Y, zem(X * 1.4, Y) - .03, mt)
        # yakın hav: yerde
        n = 70000; a = R.random(n) * 6.283; rr = np.sqrt(R.random(n)) * 1.9; P = np.stack([np.cos(a) * rr, np.sin(a) * rr, 0 * a], 1); P[:, 2] = zem(P[:, 0], P[:, 1]) + .004; v, f, j = tuyle(P, np.tile([0, 0, 1.], (n, 1)), n, .022, .00045, 3); mh, g = material('hav_yer'); g.out(g.principled(Base_Color=(.86, .74, .60), Roughness=.9, Sheen_Weight=.5)); o = ag('hav_yer', v, f, mh); s.havlar = [o]
        # fon: keçe gök, yumak güneş, yün bulutlar
        mg, g = material('gok'); o_ = g.coord('Object'); x_, y_, z_ = o_.xyz(); lf = g.noise(g.vmath('MULTIPLY', o_, (1, 1, 2.2)), 5., 8, .75, 1.2); c = g.mix((.98, .66, .50), (.60, .52, .74), (z_ + lf * 1.6).ss(1., 7.)); c = g.mix(g.scale(c, .84), c, lf.ss(.35, .65)); ark = g.val(0., 'arka'); g.out(g.addsh(g.principled(Base_Color=c, Roughness=1., Sheen_Weight=.3, Normal=g.bump(lf, .5, .06)), g.emit(g.mix((1., .62, .26), (1., .80, .50), g.vmath('DISTANCE', o_, (0, 9.6, .9), out='Value').ss(4.5, 0.)), ark * g.vmath('DISTANCE', o_, (0, 9.6, .9), out='Value').ss(11., 0.) * 4.2))); s.mg = mg
        q = np.linspace(-13, 13, 60); X, Z_ = np.meshgrid(q, np.linspace(-1, 11, 30), indexing='ij'); izgara('gok', X, 9.6 - .035 * X ** 2, Z_, mg)
        def yumak(ad, c, r, renk, sar=26, kal=.055):
            mi = iplik_mal('ip_' + ad, lambda g: g.vec(*renk)); vv, ff, tt, q = [], [], [], 0
            for i in range(sar): n_ = R.normal(size=3); n_ /= np.linalg.norm(n_); b1 = np.cross(n_, R.normal(size=3)); b1 /= np.linalg.norm(b1); b2 = np.cross(n_, b1); a = np.linspace(0, 2 * np.pi, 70); h = R.uniform(-.55, .55); Q = (np.outer(np.cos(a), b1) + np.outer(np.sin(a), b2)) * np.sqrt(1 - h * h) + n_ * h; Q *= r * (.97 + .05 * R.random()); v, f = boru('', Q + c, kal * r * 1.5, 8, ag_=False); vv.append(v); ff.append(f + q); q += len(v); tt.append(np.stack([np.repeat(np.linspace(0, 14, 70), 8), np.tile(np.arange(8) * .785, 70), np.full(560, i / sar)], 1))
            ag(ad, np.concatenate(vv), np.concatenate(ff), mi, True, dict(tw=np.concatenate(tt))); ic = ico(4, 1, 0); ic.scale = (r * .95,) * 3; ic.location = c; ic.data.materials.append(mi); return mi
        yumak('gunes', np.array([-2.15, 5.6, 2.75]), .62, HARDAL, 90, .06); mi2 = iplik_mal('ip_bag', lambda g: g.vec(*KREM)); boru('ip1', np.stack([np.full(60, -2.15) + .02 * np.sin(np.linspace(0, 9, 60)), np.full(60, 5.6), np.linspace(3.3, 9, 60)], 1), .013, 8, mi2, dict(tw=np.stack([np.repeat(np.linspace(0, 40, 60), 8), np.tile(np.arange(8) * .785, 60), np.zeros(480)], 1)))
        yumak('yumak1', np.array([1.32, 1.05, zem(1.32, 1.05) + .27]), .27, MERCAN, 80, .075); yumak('yumak2', np.array([-1.55, 1.75, zem(-1.55, 1.75) + .33]), .34, LAC, 80, .07)
        # ponponlar (ağaç ve bulut)
        def ponpon(c, r, renk, n, ad, kal=.0035, uc=None):
            mp, g = material('pp' + ad); u = g.attr('u', 'Fac'); g.out(g.principled(Base_Color=g.mix(g.scale(g.vec(*renk), .35), g.vec(*renk), u.ss(.1, .9)), Roughness=.9, Sheen_Weight=.5)); d = R.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; L = r * (.86 + .16 * R.random(n)); kv = R.normal(size=(n, 3)) * .10 * r; y = np.cross(d, R.normal(size=(n, 3))); y /= np.linalg.norm(y, axis=1)[:, None]; t = np.array([0, .35, .7, 1.]); C = d[:, None] * t[None, :, None] * L[:, None, None] + kv[:, None] * (t ** 2)[None, :, None] + c; w = kal * np.array([.8, 1, 1, .7]) * r / .3; v = np.stack([C - y[:, None] * w[None, :, None], C + y[:, None] * w[None, :, None]], 2).reshape(-1, 3); b = np.arange(n)[:, None] * 8; f = np.concatenate([b + np.array([[i, i + 1, i + 3, i + 2]]) for i in (0, 2, 4)]); return ag('pp' + ad, v, f, mp, True, dict(u=np.tile(np.repeat(t, 2), n)))
        ms, g = material('sis'); o_ = g.coord('Object'); g.out(g.principled(Base_Color=g.mix((.62, .40, .22), (.80, .58, .36), g.noise(g.vmath('MULTIPLY', o_, (3, 3, .4)), 6, 4)), Roughness=.35))
        for i, (x, y, h, r, c) in enumerate(((2.35, 2.6, 1.55, .52, MERCAN), (-2.75, 3.1, 1.75, .56, srgb((.35, .62, .55))), (3.6, 4.3, 1.3, .60, HARDAL), (-4.3, 5.2, 1.5, .7, GUL), (1.35, 5.4, 1.2, .48, srgb((.35, .62, .55))))): z = zem(x, y); boru('sis%d' % i, np.array([[x, y, z - .2], [x + .02, y, z + h]]), .03, 14, ms); ponpon(np.array([x, y, z + h]), r, c, 9000 if i < 2 else 6000, 't%d' % i)
        for i, (x, y, z, r) in enumerate(((1.7, 6.4, 3.5, .5), (2.4, 6.5, 3.4, .62), (3.1, 6.4, 3.45, .45), (-.6, 7.2, 4.1, .4), (-.05, 7.2, 4.05, .5), (-4.6, 6.6, 3.3, .5), (-5.2, 6.6, 3.2, .6))): ponpon(np.array([x, y, z]), r, (.95, .90, .86), 5000, 'b%d' % i, .006)
        # düğme çiçekler
        for i, (x, y, r, c) in enumerate(((-.78, .42, .085, MERCAN), (.92, -.28, .07, HARDAL), (.62, .95, .09, LAC), (-1.15, -.1, .06, HARDAL), (-.5, 1.5, .10, GUL), (1.75, .55, .08, srgb((.35, .62, .55))))):
            md, g = material('dug%d' % i); g.out(g.principled(Base_Color=c, Roughness=.22, Coat_Weight=.5, Subsurface_Weight=.15, Subsurface_Scale=.05)); p = [(0, .010), (.55, .010), (.62, .016), (.74, .034), (.88, .036), (1., .018), (.98, 0), (0, 0)]; o = donel('dugme%d' % i, np.array([(a * r, b * r * 5.5) for a, b in p]), 48, md); z = zem(x, y); o.location = (x, y, z + .03); o.rotation_euler = (.35 + .2 * np.sin(i), .2 * np.cos(i * 2), i)
            for q in range(4): a = q * 1.571 + .785 + i; b = ico(2, 0, 0); b.scale = (r * .13, r * .13, r * .10); M = o.rotation_euler.to_matrix(); b.location = Vector((x, y, z + .03)) + M @ Vector((np.cos(a) * r * .28, np.sin(a) * r * .28, r * .06)); b.data.materials.append(bpy.data.materials['biyik_yun'] if 0 else mt)
        # tohum: yünden, ve sökülen ip
        mw, g = material('tohum_yun'); g.out(g.principled(Base_Color=(.95, .90, .82), Roughness=.9, Sheen_Weight=.6)); mc, g = material('tohum_cek'); g.out(g.principled(Base_Color=(.30, .13, .06), Roughness=.9, Sheen_Weight=.5)); s.t = tohum_yap(mw, mc, .20, 'ty', 60, .0021)
        s.ip = None; s.m_ip = iplik_mal('ip_siyah', lambda g: g.vec(.018, .021, .022))
    def tohum_koy(s, k):
        u = K.ss(196, 211, k); e = 1 - u; p = K.KONMA + np.array([-.35 * e + .06 * np.sin(k * .3) * e, .85 * e, .30 * e]); ex, ez = .3 * np.sin(k * .33) * e, .4 * np.cos(k * .27) * e
        if k >= 211: s.f.ob.update_tag(); v = s.f.dunya('ust', K.KONMA * BOYPX); p = np.array([v.x, v.z, -v.y]); ex += float(K.toplam(k)[0]) * .8
        if k > 240: q = (k - 240) / 30; p = p + np.array([.2 * q, .9 * q - 2 * q * q, 2.4 * q])
        s.t.location = bl(p); s.t.rotation_euler = (ex, ez, k * .02); s.t.scale = (1. if 194 < k < 262 else 1e-4,) * 3
        for a in ('location', 'rotation_euler', 'scale'): s.t.keyframe_insert(a, frame=k)
    def sokum(s, k): return .30 * float(K.ss(174, 187, k)) * (1 - float(K.us(238.5, 243, k))) * (k < 300)
    def anahtar(s, k):
        s.filiz_koy(s.f, k); bpy.context.view_layer.update(); s.tohum_koy(k); s.deger(s.mat, 'yuz', YUZLER.index(K.yuz(k)), k); s.deger(s.f.m_biyik, 'sokum', s.sokum(k), k); kap = float(K.ss(239, 246, k)) if k < 300 else 0.; s.deger(s.mg, 'arka', kap, k); s.deger(s.dunya, 'fon', 1 - .97 * kap, k)
        for l, e in zip(s.L, s.E0): l.data.energy = e * (1 - kap) + .001; l.data.keyframe_insert('energy', frame=k)
    def dogrula(s): super().dogrula(); dogrusal(s.mat.node_tree, sabit=True)
    def kare(s, k):
        if s.ip: bpy.data.objects.remove(s.ip); s.ip = None
        sk = s.sokum(k)
        if sk > .004 and 170 < k < 244:                            # kopan uçtan eline giden ip + sarkan artık
            C, R_, S_ = s.f.om[1]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); L /= L[-1]; q = np.array([np.interp(1 - sk, L, C[:, i]) for i in range(3)]); a = np.array(s.f.dunya('biyik_sag', q)); b = np.array(s.f.dunya('dirsek_sag', EL[1] + Vector((10, -22, 10)))); t = np.linspace(0, 1, 40)[:, None]; sr = .05 + .55 * sk; P1 = a * (1 - t) + b * t + np.array([0, 0, -1]) * sr * 4 * t * (1 - t) * .30 + np.stack([.012 * np.sin(t[:, 0] * 30) * np.sin(np.pi * t[:, 0]), .012 * np.cos(t[:, 0] * 26) * np.sin(np.pi * t[:, 0]), 0 * t[:, 0]], 1); u = np.linspace(0, 1, 130)[1:]; bz = max(b[2] - .01, .05); P2 = np.stack([b[0] + .035 * np.sin(u * 19) * u, b[1] - .035 * np.cos(u * 15) * u, b[2] - np.minimum(u * sk * 2.6, bz)], 1); yk_ = np.clip(u * sk * 2.6 - bz, 0, 1); P2[:, 0] += .075 * np.sin(yk_ * 34) * np.clip(yk_ * 9, 0, 1) * (1 + yk_); P2[:, 1] += .05 * (np.cos(yk_ * 34) - 1) * np.clip(yk_ * 9, 0, 1) - .03 * yk_; P2[:, 2] += .012 * np.abs(np.sin(yk_ * 17)) * (yk_ > 0); P = np.concatenate([P1, P2]); n = len(P); s.ip = boru('ip', P, .0085, 8, s.m_ip, dict(tw=np.stack([np.repeat(np.linspace(0, 40, n), 8), np.tile(np.arange(8) * .785, n), np.zeros(n * 8)], 1)))
        elif s.t.scale.x > .5: pass
