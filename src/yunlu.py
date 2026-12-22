"""Örgü ve keçe Filiz: her ilmek gerçek iplik geometrisi, bıyık bükülmüş kalın yün, yapraklar keçe, yüz nakış."""
from filiz import *; from nodes import *; from cel import *; from ortak import boru
from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree
D = DATA; RG = np.random.default_rng(11)
def iplik_mal(ad, renk_f, puruz=.8, tuy=1.):
    m, g = material(ad); tw = g.attr('tw'); s, a, r = tw.xyz(); k = (a + s * 5.2 + r * 6.28).sin() * .5 + .5; k2 = (a * 2. + s * 23. + r * 9.).sin() * .5 + .5; c = renk_f(g); c = g.mix(g.scale(c, .60), c, k.ss(0., .55)); c = g.scale(c, r * .16 + .92); h = k * .75 + k2 * .25 + g.noise(g.vec(s * 6., a * .5, r * 40.), 6., 3) * .5
    g.out(g.principled(Base_Color=c, Roughness=puruz, Sheen_Weight=.55 * tuy, Sheen_Roughness=.45, Subsurface_Weight=.10, Subsurface_Radius=(.02, .02, .02), Subsurface_Scale=.4, Normal=g.bump(h, .55, .004))); return m
def ilmek_sablon(ns=9, na=7):
    """Birim hücrede V ilmek: iki şişkin iplik ayağı. dönüş: (V (u,v,n)), F, tw(s,açı)"""
    Vs, Fs, Ts = [], [], []
    for yan in (-1, 1):
        s = np.linspace(0, 1, ns); C = np.stack([yan * (.045 + .235 * np.sin(s * np.pi * .5) ** 1.1), -.64 + 1.28 * s, .02 + .15 * np.sin(np.pi * s)], 1); r = .205 * np.sin(np.pi * (.10 + .80 * s)) ** .55; V_, F_ = boru('', C, r, na, ag_=False); n = sum(len(v) for v in Vs); Vs.append(V_); Fs.append(F_ + n); Ts.append(np.stack([np.repeat(s, na), np.tile(np.arange(na) * 2 * np.pi / na * yan, ns)], 1))
    return np.concatenate(Vs), np.concatenate(Fs), np.concatenate(Ts)
def isinla(P, T, eksen, yon):
    """Eksen noktalarından dışa ışın: yüzey noktası ve normali"""
    b = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(int(i) for i in t) for t in T]); H, N = [], []
    for e, d in zip(eksen, yon):
        h = b.ray_cast(Vector(e), Vector(d)); H.append(h[0] if h[0] is not None else (np.nan,) * 3); N.append(h[1] if h[1] is not None else (0, 0, 1))
    return np.array(H, float), np.array(N, float)
def agirlik(P, ref='yesil', maske=None):
    """En yakın özgün köşenin kemik ağırlıkları"""
    p, i, w = D[ref + '_p'], D[ref + '_i'], D[ref + '_w']
    if maske is not None: p, i, w = p[maske], i[maske], w[maske]
    a = 2; t = KDTree(len(p[::a])); [t.insert(q, k) for k, q in enumerate(p[::a])]; t.balance(); u, inv = np.unique(np.round(np.asarray(P) / 3).astype(int), axis=0, return_inverse=True); j = np.array([t.find(q * 3.)[1] for q in u])[inv.ravel()] * a; return i[j], w[j]
def altag(ref, maske):
    P, T = D[ref + '_p'], D[ref + '_t']; t = T[maske[T].all(1)]; u, inv = np.unique(t, return_inverse=True); return P[u], inv.reshape(-1, 3), u
def ilmekle(H, N, yuk, en, boy_, ek=.0):
    """H konum, N normal, yuk yukarı yön, en/boy ilmek ölçüsü (px) -> birleşik ağ + ilmek indisi"""
    V0, F0, T0 = ilmek_sablon(); N = N / np.linalg.norm(N, axis=1)[:, None]; Y = yuk - N * (yuk * N).sum(1)[:, None]; Y /= np.linalg.norm(Y, axis=1)[:, None]; X = np.cross(Y, N); m, n = len(H), len(V0); en = np.broadcast_to(en, (m,)); boy_ = np.broadcast_to(boy_, (m,))
    P = H[:, None] + X[:, None] * (V0[None, :, :1] * en[:, None, None]) + Y[:, None] * (V0[None, :, 1:2] * boy_[:, None, None]) + N[:, None] * (V0[None, :, 2:3] * en[:, None, None] + ek); F = (F0[None] + np.arange(m)[:, None, None] * n).reshape(-1, 4); r = np.repeat(RG.random(m), n); return P.reshape(-1, 3), F, np.concatenate([np.tile(T0, (m, 1)), r[:, None]], 1), np.repeat(np.arange(m), n)
def omurga():
    """Bıyığın iki yarısının üç boyutlu omurgası ve yarıçapı (özgün ağdan)"""
    P, k = D['biyik_p'], D['biyik_k'].astype(int); O = []
    for yan in (-1, 1):
        m = (P[:, 0] < 4) if yan < 0 else (P[:, 0] >= 4); K = np.unique(k[m]); C = []; R = []; S = []
        for q in range(0, 256, 6):
            j = m & (abs(k - q) <= 5)
            if j.sum() > 12: c = (P[j].min(0) + P[j].max(0)) / 2; c = P[j].mean(0); C.append(c); R.append(np.median(np.linalg.norm(P[j] - c, axis=1))); S.append(q / 255)
        O.append((np.array(C), np.array(R), np.array(S)))
    return O
def tuyle(P, N, n, boy_, kal, tohum=0):
    """Yüzeyden çıkan kısa hav: derili ince şeritler. P,N köşe örnekleri. dönüş V,F, kaynak indisi"""
    g = np.random.default_rng(tohum); j = g.integers(0, len(P), n); d = N[j] + g.normal(size=(n, 3)) * .75; d /= np.linalg.norm(d, axis=1)[:, None]; kv = g.normal(size=(n, 3)) * .55; L = boy_ * (.35 + g.random(n) ** 2 * 1.0); y = np.cross(d, g.normal(size=(n, 3))); y /= np.linalg.norm(y, axis=1)[:, None]; s = np.array([0, .5, 1.]); C = P[j][:, None] + (d[:, None] * s[None, :, None] + kv[:, None] * (s ** 2)[None, :, None] * .5) * L[:, None, None]; w = kal * np.array([1, .8, .35])
    V_ = np.stack([C - y[:, None] * w[None, :, None], C + y[:, None] * w[None, :, None]], 2).reshape(-1, 3); b = np.arange(n)[:, None] * 6; F = np.stack([b + [[0, 1, 3, 2]], b + [[2, 3, 5, 4]]], 1).reshape(-1, 4) if False else np.concatenate([b + np.array([[0, 1, 3, 2]]), b + np.array([[2, 3, 5, 4]])]); return V_, F, np.repeat(j, 6)
YES, TUR, KOY = srgb((.216, .816, .588)), srgb((.10, .80, .72)), (.012, .014, .014)
class YunFiliz(Filiz):
    def ordu(s):
        P, T, K = D['yesil_p'], D['yesil_t'], D['yesil_k']; renk = lambda g: g.mix(YES, g.scale(g.vec(*YES), .80), g.attr('o').xyz()[1].ss(420., 170.) * .5); s.m_yes = iplik_mal('iplik_yes', renk); m = K == 0; Pb, Tb, _ = altag('yesil', m); yb = np.arange(170, 640, 1.)
        # gövde: meridyen boyunca eşit aralıklı sıralar
        yon0 = [(1, 0, 0)] * len(yb); r0 = np.array([abs(Pb[abs(Pb[:, 1] - y) < 4][:, 0]).max() if (abs(Pb[:, 1] - y) < 4).any() else 0 for y in yb]); L = np.cumsum(np.hypot(np.gradient(r0), 1)); ns = 25; yr = np.interp(np.linspace(L[0] + 6, L[-1] - 4, ns), L, yb); rr = np.interp(yr, yb, r0); hb = (L[-1] - L[0]) / ns; E, Dn, W, Hh = [], [], [], []
        for i, (y, r) in enumerate(zip(yr, rr)):
            c = 44 if r > 95 else 30 if r > 60 else 20 if r > 34 else 12; cz = Pb[abs(Pb[:, 1] - y) < 5][:, 2]; cz = (cz.min() + cz.max()) / 2; a = (np.arange(c) + .5) / c * 2 * np.pi; E.append(np.stack([0 * a, 0 * a + y, 0 * a + cz], 1)); Dn.append(np.stack([np.sin(a), 0 * a, np.cos(a)], 1)); W.append(np.full(c, 2 * np.pi * max(r, 14) / c * 1.04)); Hh.append(np.full(c, hb * 1.06))
        H, N = isinla(Pb, Tb, np.concatenate(E), np.concatenate(Dn)); ok = np.isfinite(H[:, 0]); H, N, W, Hh = H[ok], N[ok], np.concatenate(W)[ok], np.concatenate(Hh)[ok]; N = np.where(((N * np.concatenate(Dn)[ok]).sum(1) < 0)[:, None], -N, N)
        V_, F, tw, ii = ilmekle(H, N, np.tile([0, 1., 0], (len(H), 1)), W, Hh, -4.); wi, ww = agirlik(H, 'yesil', m); s.ag('ilmek', V_, F, wi[ii], ww[ii], dict(tw=tw), s.m_yes); HP, HN = [V_[::3]], [N[ii][::3]]; HW = [(wi[ii][::3], ww[ii][::3])]
        # kollar ve bacaklar: eksen boyunca halkalar
        for ref, msk, uclar, r in (('kol', None, [((-160, 392, -40), (-184, 330, -60), (-206, 262, -48)), ((160, 392, -40), (184, 330, -60), (206, 262, -48))], 24.), ('yesil', K == 4, [((-60, 188, -6), (-66, 130, -2), (-73, 88, 2)), ((60, 188, -6), (66, 130, -2), (73, 88, 2))], 30.)):
            Pp, Tp = (D[ref + '_p'], D[ref + '_t']) if msk is None else altag(ref, msk)[:2]
            for uc in uclar:
                uc = np.array(uc, float); q = np.linspace(0, 1, 7); X = np.stack([np.interp(q, [0, .5, 1], uc[:, i]) for i in range(3)], 1); tg = np.gradient(X, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; E, Dn, U = [], [], []
                for x, t in zip(X, tg): a = (np.arange(9) + .5) / 9 * 2 * np.pi; b1 = np.cross(t, [0, 0, 1.]); b1 /= np.linalg.norm(b1); b2 = np.cross(t, b1); d = np.outer(np.cos(a), b1) + np.outer(np.sin(a), b2); E.append(np.tile(x, (9, 1))); Dn.append(d); U.append(np.tile(-t, (9, 1)))
                E, Dn, U = map(np.concatenate, (E, Dn, U)); H, N = isinla(Pp, Tp, E, Dn); ok = np.isfinite(H[:, 0]) & (np.linalg.norm(H - E, axis=1) < r * 2.2); H, N, U = H[ok], Dn[ok], U[ok]; V_, F, tw, ii = ilmekle(H, N, U, 2 * np.pi * r / 9 * 1.05, 22., -2.); wi, ww = agirlik(H, ref, msk); s.ag('ilmek' + str(len(s.parca)), V_, F, wi[ii], ww[ii], dict(tw=tw), s.m_yes); HP.append(V_[::3]); HN.append(N[ii][::3]); HW.append((wi[ii][::3], ww[ii][::3]))
        # keçe: yapraklar, eller, ayaklar
        m_, g = material('kece'); t = taban(g); c = g.mix(YES, TUR, t['turkuaz']); c = g.mix(c, TUR, t['K'].gt(2.5) * t['K'].lt(3.5)); lif = g.noise(g.vmath('MULTIPLY', t['o'], (.05, .05, .05)), 6., 8, .75, 1.6); lif2 = g.noise(g.vmath('MULTIPLY', t['o'], (.3, .06, .3)), 3., 5, .7, 2.); c = g.mix(g.scale(c, .72), c, lif.ss(.32, .62)); dm = t['damar']; dk = (g.vmath('DOT_PRODUCT', t['o'], (.7, .7, 0), out='Value') * .55).sin() * .5 + .5; c = g.mix(c, g.mix((.55, .80, .55), (.90, 1., .86), dk), dm)
        g.out(g.principled(Base_Color=c, Roughness=.95, Sheen_Weight=.8, Sheen_Roughness=.5, Normal=g.bump(lif * .6 + lif2 * .4 + dm * (dk * .5 + 1.2), .8, .006))); s.m_kece = m_
        for ref, msk in (('yesil', (K == 1) | (K == 2) | ((K == 4) & (P[:, 1] < 104)) | ((K == 0) & (P[:, 1] > 600))), ('kol', D['kol_p'][:, 1] < 275)):
            Pp, Tp, u = altag(ref, msk); w_ = (D[ref + '_i'][u], D[ref + '_w'][u]); N = D[ref + '_n'][u]; s.ag('kece' + str(len(s.parca)), Pp + N * 1., Tp, *w_, dict(K=D[ref + '_k'][u] if ref == 'yesil' else np.full(len(u), 3.)), m_); j = np.arange(0, len(u), 2); HP.append(Pp[j]); HN.append(N[j]); HW.append((w_[0][j], w_[1][j]))
        # hav
        nk = [26000 if i == 0 else 2500 if i < 5 else 16000 if i == 5 else 5000 for i in range(len(HP))]; mt, g = material('hav'); g.out(g.principled(Base_Color=g.mix(YES, (.55, .95, .78), .35), Roughness=.9, Sheen_Weight=.6)); VV, FF, WI, WW = [], [], [], []; q = 0
        for i, (a, b) in enumerate(zip(HP, HN)): v, f, j = tuyle(a, b, nk[i], 15. if i < 5 else 10., .42, i); VV.append(v); FF.append(f + q); q += len(v); WI.append(HW[i][0][j]); WW.append(HW[i][1][j])
        s.ag('hav', np.concatenate(VV), np.concatenate(FF), np.concatenate(WI), np.concatenate(WW), None, mt)
        # yüz: ince yükseltilmiş nakış katmanı
        msk = (K == 0) & (P[:, 2] > 20) & (P[:, 1] > 350) & (P[:, 1] < 640); Pp, Tp, u = altag('yesil', msk); my, g = material('nakis'); mu, *_ = yuz_maske(g, g.attr('o')); o = g.attr('o'); dk = (g.vmath('DOT_PRODUCT', o, (.25, .97, 0), out='Value') * 1.5).sin() * .5 + .5; g.out(g.mixsh(g.transp(), g.principled(Base_Color=(.006, .007, .008), Roughness=.62, Sheen_Weight=.05, Specular_IOR_Level=.25, Normal=g.bump(dk, .30, .002)), mu.gt(.5))); s.m_yuz = my
        for kat in (13., 15., 17.): s.ag('nakis' + str(int(kat)), Pp + D['yesil_n'][u] * kat, Tp, D['yesil_i'][u], D['yesil_w'][u], None, my)
        # bıyık: bükülmüş kalın iplik; sökülme payı 'sokum' ile
        mb, g = material('biyik_yun'); tw = g.attr('tw'); s_, a, r = tw.xyz(); k = (a + s_ * 60. + r * 6.28).sin() * .5 + .5; lf = g.noise(g.vec(s_ * 90., a * .7, r * 50.), 3., 5, .7); c = g.mix((.004, .005, .006), (.022, .026, .028), k * .6 + lf * .5); sk = g.val(0., 'sokum'); g.out(g.mixsh(g.principled(Base_Color=c, Roughness=.55, Sheen_Weight=.16, Sheen_Roughness=.35, Normal=g.bump(k + lf * .6, .6, .005)), g.transp(), g.attr('uc', 'Fac').gt(1. - sk))); s.m_biyik = mb; VV, FF, TW, UC, q = [], [], [], [], 0; s.om = omurga(); hv = []
        for yan, (C, R, S) in zip((-1, 1), s.om):
            u = np.linspace(0, 1, 150); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); L /= L[-1]; X = np.stack([np.interp(u, L, C[:, i]) for i in range(3)], 1); rr = np.interp(u, L, R)
            for _ in range(4): X[1:-1] = (X[:-2] + 2 * X[1:-1] + X[2:]) / 4; rr[1:-1] = (rr[:-2] + 2 * rr[1:-1] + rr[2:]) / 4
            if yan < 0 and X[0, 0] < X[-1, 0]: pass
            tg = np.gradient(X, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; n1 = np.cross(tg, [0, 0, 1.]); n1 /= np.linalg.norm(n1, axis=1)[:, None]; n2 = np.cross(tg, n1); uz = np.linalg.norm(np.gradient(X, axis=0), axis=1).cumsum(); M = 9
            for j in range(M): f = 2 * np.pi * j / M + uz * .021 * yan; Y = X + (n1 * np.cos(f)[:, None] + n2 * np.sin(f)[:, None]) * (rr * .60)[:, None]; v, fc = boru('', Y, rr * .40 + .6, 10, ag_=False); VV.append(v); FF.append(fc + q); q += len(v); TW.append(np.stack([np.repeat(u, 10), np.tile(np.arange(10) * .628, 150), np.full(1500, j / M)], 1)); UC.append(np.repeat(np.where(yan > 0, u, 0), 10))
            hv.append((X, n1, n2, rr))
        VV = np.concatenate(VV); wi, ww = agirlik(VV, 'biyik'); s.ag('biyik', VV, np.concatenate(FF), wi, ww, dict(tw=np.concatenate(TW), uc=np.concatenate(UC)), mb); c = VV.reshape(-1, 10, 3); N = (c - c.mean(1, keepdims=True)).reshape(-1, 3); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; v, f, j = tuyle(VV, N, 14000, 16., .5, 99); s.ag('biyik_hav', v, f, wi[j], ww[j], dict(tw=np.zeros((len(v), 3)), uc=np.concatenate(UC)[j]), mb); return s
