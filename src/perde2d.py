"""KARAGÖZ perdesi: deri tasvirler 2B hesaplanır (arkadan ışık, deri geçirgenliği, delikler, perdeden uzaklaşınca bulanan gölge).
python src/perde2d.py [kareler]  -> cache/perde/NNNN.png (sRGB kodlu ışık, 1.0 = 1.25 kat)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kurgu as K
from kurgu import ss, us, ara, son, yav, hiz
KOK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); D = {k: v for k, v in np.load(KOK + '/veri/filiz.npz').items()}; W, H = 1920, 1080; lin = lambda c: np.where(np.asarray(c, float) <= .04045, np.asarray(c, float) / 12.92, ((np.asarray(c, float) + .055) / 1.055) ** 2.4).astype(np.float32)
CW, CH, OX, OY = 1240, 1320, 600, 1250; cv2.setNumThreads(3)
def raster(ref, m):
    P, T = D[ref + '_p'], D[ref + '_t']; t = T[m[T].all(1)]; q = np.stack([P[:, 0] + OX, OY - P[:, 1]], 1); I = np.zeros((CH, CW), np.uint8)
    for a in np.round(q[t] * 8).astype(np.int32): cv2.fillConvexPoly(I, a, 255, cv2.LINE_AA, 3)
    I = cv2.morphologyEx(I, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); return I.astype(np.float32) / 255
def baskin(ref): return D[ref + '_i'][np.arange(len(D[ref + '_i'])), D[ref + '_w'].argmax(1)]
def konturla(A): return np.concatenate([c[:, 0] for c in cv2.findContours((A > .5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]])
def uzak(A): return cv2.distanceTransform((A > .5).astype(np.uint8), cv2.DIST_L2, 5)
def deri(A, renk, ic=22, adim=17, delik=3.4, kon=6.5, koyu=.03, benek=1):
    """Bir tasvir parçası: renkli yarı saydam deri, kalın siyah kontur, kenar boyunca nevregan delikleri"""
    d = uzak(A); r = np.random.default_rng(benek); n = cv2.GaussianBlur(r.normal(size=A.shape).astype(np.float32), (0, 0), 14) * 14; n2 = cv2.GaussianBlur(r.normal(size=A.shape).astype(np.float32), (0, 0), 2.5) * 2.5; c = lin(renk)[None, None] * np.clip(1 + .16 * n + .10 * n2, .5, 1.6)[..., None]; k = np.clip((kon - d) / 2 + .5, 0, 1)[..., None]; T = c * (1 - k) + koyu * k; ip = np.clip(1.6 - np.abs(d - ic * .62), 0, 1)[..., None] * .55; T = T * (1 - ip) + koyu * ip
    I = (d > ic).astype(np.uint8); L = cv2.findContours(I, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]; B = np.zeros(A.shape, np.uint8)
    for c_ in L:
        if len(c_) > 60:
            for i in range(0, len(c_) - adim // 2, adim): cv2.circle(B, tuple(int(v) for v in np.round(c_[i, 0] * 8)), int(delik * 8), 255, -1, cv2.LINE_AA, 3)
    b = (B / 255.).astype(np.float32)[..., None]; T = T * (1 - b) + 1.0 * b; return T.astype(np.float32), A[..., None].astype(np.float32)
MINT, TURK = (.36, .90, .58), (.10, .80, .74)
def parcalar():
    y, by = D['yesil_k'], baskin('yesil'); P = D['yesil_p']; Y = {}; yp = cv2.imread(KOK + '/veri/yaprak.png').astype(np.float32) / 255; M = np.float32([[2048 / 1254, 0, (590 - OX) * 2048 / 1254], [0, 2048 / 1254, (627 + 535 - OY) * 2048 / 1254]]); Mi = lambda I: cv2.warpAffine(I, M, (CW, CH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); dm, tu = Mi(yp[..., 2]), Mi(yp[..., 1])
    # not: yaprak önden bakışta 2000/(2000-z) büyütmesiz çizilir, damarlar buna yakın oturur
    A = raster('yesil', ((y == 0) & (P[:, 1] < 720))); T, a = deri(A, MINT, 26, 19, 3.6)
    B = np.zeros(A.shape, np.uint8)                              # göbekte lale oyması ve kemer
    lale = lambda cx, cy, s: [np.int32(np.round((np.array(q, float) * s + [cx, cy]) * 8)) for q in ([[0, -34], [13, -12], [9, 12], [0, 20], [-9, 12], [-13, -12]], [[18, -26], [27, -4], [17, 14], [5, 24], [15, 6]], [[-18, -26], [-27, -4], [-17, 14], [-5, 24], [-15, 6]])]
    for q in lale(OX, OY - 262, 1.35): cv2.fillPoly(B, [q], 255, cv2.LINE_AA, 3)
    for i in range(-5, 6): cv2.circle(B, (int((OX + i * 27) * 8), int((OY - 330 + 5.5 * abs(i) ** 1.25 * .0 + 0) * 8)), int(4.6 * 8), 255, -1, cv2.LINE_AA, 3)
    b = (B / 255.).astype(np.float32)[..., None]; T = T * (1 - b) + lin((1., .62, .30))[None, None] * b; Y['govde'] = (T, a)
    for ad, m, r in (('yaprak_sol', (y == 1) & np.isin(by, (2, 3)), 0), ('yaprak_sag', (y == 1) & np.isin(by, (4, 5)), 1)):
        A = raster('yesil', m | ((y == 1) & (P[:, 1] < 690) & ((P[:, 0] < 0) if r == 0 else (P[:, 0] >= -8)))); T, a = deri(A, (.45, .88, .34), 20, 15, 3.2, benek=2 + r); t = (tu * A)[..., None]; k = (T.mean(-1, keepdims=True) > .08); T = np.where(k & (T.max(-1, keepdims=True) < .97), T * (1 - t) + lin(TURK)[None, None] * t, T); v = np.clip(dm * 1.4, 0, 1)[..., None]; kv = np.clip(cv2.dilate(dm, np.ones((9, 9))) * 1.3, 0, 1)[..., None]; T = T * (1 - kv * .9) + .02 * kv * .9; T = T * (1 - v) + np.float32([1., .93, .70]) * v; Y[ad] = (T, a)
    bk = D['biyik_p'][:, 0]
    for ad, m in (('biyik_sol', bk < 12), ('biyik_sag', bk > -4)):
        A = raster('biyik', m); T, a = deri(A, (.10, .07, .06), 15, 21, 3.0, 5, .006, 5); d = uzak(A); sr = np.clip(1.8 - np.abs(d - d.max() * .80), 0, 1)[..., None] * 0; Y[ad] = (T, a)
    k = D['kol_p']; bk = baskin('kol')
    for i, s in enumerate(('sol', 'sag')):
        yx = k[:, 0] < 0 if i == 0 else k[:, 0] > 0; A = raster('kol', yx & (k[:, 1] > 292)); A = np.maximum(A, disk(((-1, 1)[i] * 160 + OX, OY - 392), 25)); Y['kol_' + s] = deri(A, MINT, 99, 15, 3, 5.5, benek=7); A = raster('kol', yx & (k[:, 1] < 338)); T, a = deri(A, MINT, 99, 15, 3, 5.5, benek=8); yy = (np.arange(CH)[:, None] > OY - 252).astype(np.float32)[..., None]; T = np.where((yy > 0) & (T.max(-1, keepdims=True) > .06), lin(TURK)[None, None], T).astype(np.float32); Y['el_' + s] = (T, a)
        m = (y == 4) & (P[:, 0] < 0 if i == 0 else P[:, 0] > 0); A = raster('yesil', m); A = np.maximum(A, disk(((-1, 1)[i] * 62 + OX, OY - 176), 27)); Y['bacak_' + s] = deri(A, (.95, .36, .20) if 0 else MINT, 20, 15, 3., 6, benek=9)
    return Y
def disk(c, r): Y_, X_ = np.mgrid[:CH, :CW]; return np.clip(r - np.hypot(X_ - c[0], Y_ - c[1]) + .5, 0, 1).astype(np.float32)
def tohum_tasvir():
    I = np.zeros((520, 520), np.uint8); C = (260, 250); g = np.zeros((520, 520), np.uint8)
    for i in range(17):
        a = np.pi * (1.0 + (i - 8) * .0 + i / 16 * 1.0); q = (C[0] + 205 * np.cos(a), C[1] + 205 * np.sin(a)); cv2.line(I, C, (int(q[0]), int(q[1])), 255, 9, cv2.LINE_AA); cv2.circle(I, (int(q[0]), int(q[1])), 17, 255, -1, cv2.LINE_AA); m = (C[0] + 150 * np.cos(a), C[1] + 150 * np.sin(a)); cv2.circle(g, (int(q[0]), int(q[1])), 7, 255, -1, cv2.LINE_AA)
    cv2.ellipse(I, C, (118, 118), 0, 180, 360, 255, -1, cv2.LINE_AA); cv2.line(I, C, (260, 420), 255, 15, cv2.LINE_AA); cv2.ellipse(I, (260, 452), (25, 52), 0, 0, 360, 255, -1, cv2.LINE_AA); A = I.astype(np.float32) / 255; T, a = deri(A, (1., .84, .42), 11, 13, 2.6, 4.5, benek=4); d = np.zeros(I.shape, np.float32); cv2.ellipse(d, (260, 452), (25, 52), 0, 0, 360, 1, -1, cv2.LINE_AA); T = np.where((d[..., None] > .5) & (T.max(-1, keepdims=True) > .06), lin((.88, .30, .16))[None, None], T); b = (g / 255.)[..., None]; T = T * (1 - b) + b
    for i in range(1, 9): a_ = np.pi * (1 + i / 9); q = (260 + 72 * np.cos(a_), 250 + 72 * np.sin(a_)); cv2.circle(T, (int(q[0]), int(q[1])), 8, (1., 1., 1.), -1, cv2.LINE_AA)
    return T.astype(np.float32), a
def servi(tur):
    """Göstermelik: kenarlardaki oymalı servi ve köşk"""
    I = np.zeros((1000, 460), np.uint8)
    if tur == 0: y = np.linspace(0, 1, 60); w = 138 * np.sin(np.pi * y ** 1.55) ** .75 * (1 + .05 * np.sin(y * 60)); p = np.concatenate([np.stack([230 - w, 40 + 800 * y], 1), np.stack([230 + w, 40 + 800 * y], 1)[::-1]]); cv2.fillPoly(I, [np.int32(p * 8)], 255, cv2.LINE_AA, 3); cv2.rectangle(I, (208, 820), (252, 990), 255, -1); T, a = deri(I.astype(np.float32) / 255, (.16, .50, .28), 24, 21, 4.4, 8, benek=21)
    else:
        R_ = lambda a, b, c, d: cv2.rectangle(I, (a, b), (c, d), 255, -1); R_(96, 640, 364, 990); R_(40, 430, 420, 652); cv2.fillPoly(I, [np.int32([[70, 652], [96, 720], [96, 652]]), np.int32([[390, 652], [364, 720], [364, 652]])], 255, cv2.LINE_AA); u = np.linspace(0, 1, 40); kb = np.concatenate([np.stack([0 + 230 * u ** .62, 440 - 190 * u ** 1.9], 1), np.stack([460 - 230 * u[::-1] ** .62, 440 - 190 * u[::-1] ** 1.9], 1)]); cv2.fillPoly(I, [np.int32(kb * 8)], 255, cv2.LINE_AA, 3); cv2.line(I, (230, 260), (230, 170), 255, 9, cv2.LINE_AA); cv2.circle(I, (230, 215), 17, 255, -1, cv2.LINE_AA); cv2.ellipse(I, (240, 160), (22, 22), 0, 40, 320, 255, 10, cv2.LINE_AA); T, a = deri(I.astype(np.float32) / 255, (.86, .28, .20), 20, 21, 4.2, 8, benek=22); SR = tuple(float(v) for v in lin((1., .80, .30))); LC = tuple(float(v) for v in lin((.22, .45, .66)))
        def kemer(x, y, w, h, c):
            p = np.concatenate([[[x - w, y + h], [x - w, y]], np.stack([x - w * np.cos(np.linspace(0, np.pi, 24)), y - w * 1.25 * np.sin(np.linspace(0, np.pi, 24)) ** .8], 1), [[x + w, y + h]]]); cv2.fillPoly(T, [np.int32(p * 8)], c, cv2.LINE_AA, 3); cv2.polylines(T, [np.int32(p * 8)], True, (.02,) * 3, 8, cv2.LINE_AA, 3); [cv2.line(T, (int(x - w), int(y + h * q)), (int(x + w), int(y + h * q)), (.02,) * 3, 4) for q in (.33, .66)]; cv2.line(T, (x, int(y - w * 1.2)), (x, y + h), (.02,) * 3, 4)
        [kemer(x, 535, 34, 80, SR) for x in (105, 190, 275, 355)]; kemer(155, 780, 30, 92, LC); kemer(305, 780, 30, 92, LC); kemer(230, 800, 34, 190, SR); m = (I > 0) & (np.arange(1000)[:, None] < 425); T = np.where(m[..., None] & (T.max(-1, keepdims=True) > .06) & (T.max(-1, keepdims=True) < .97), T * lin((.45, 1., 1.))[None, None] * 1.2 + lin((.10, .16, .30))[None, None], T).astype(np.float32)
    if tur == 0:
        for i in range(9): y_ = 170 + i * 72; w_ = 138 * np.sin(np.pi * ((y_ - 40) / 800) ** 1.55) ** .75 * .50; [cv2.ellipse(T, (int(230 + s * w_), y_), (9, 24), s * 35, 0, 360, (1., .9, .6), -1, cv2.LINE_AA) for s in (-1, 1)]
    return T, a
def mat(piv, a, s=1., t=(0, 0)):
    c, n = np.cos(a) * s, np.sin(a) * s; return np.array([[c, n, piv[0] - c * piv[0] - n * piv[1] + t[0]], [-n, c, piv[1] + n * piv[0] - c * piv[1] + t[1]], [0, 0, 1]])   # a>0: saat yönü tersine (ekranda)
def bas(L, P, M, bul=0., renk=1.):
    """Işığa tasviri bas: L *= 1-α+α·c; renk 0: siluet"""
    T, a = P; M = M[:2].astype(np.float32); A = cv2.warpAffine(a[..., 0], M, (W, H), flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR); C = cv2.warpAffine(T * a, M, (W, H), flags=cv2.INTER_LINEAR)
    if bul > .4: A, C = cv2.GaussianBlur(A, (0, 0), bul), cv2.GaussianBlur(C, (0, 0), bul)
    L *= 1 - A[..., None] + C * renk + A[..., None] * .012 * (1 - renk)
def oyun(k):
    """Kuklanın hareketi: def vuruşlarında sıçrar, sopasını fark eder, ters döner"""
    v = (k - 240) / 15.; f = v % 1; can = ss(258, 266, k) * (1 - ss(334, 340, k)); hop = can * abs(np.sin(np.pi * v)) ** .8; yan = can * np.sin(np.pi * v); e, ez, ya, bk, cr = K.toplam(k) if k > 300 else (K.toplam(k) * (1 - ss(250, 262, k)))
    sag = ara(k, [(262, 0), (268, 1.5, yav), (276, .6), (283, 2.0, yav), (290, 1.2), (298, 2.3, yav), (306, .2), (326, .2), (332, .9, yav), (346, 1.4), (359, 1.6), (361, -.5, hiz), (370, .1)]); don = 1 - 2 * us(286, 290, k) + 2 * us(300, 304, k)
    kal = K.ss(262, 276, k) * -90 + K.ss(292, 312, k) * 90 * 0 + K.us(304, 320, k) * 90
    return dict(x=kal, y=-34 * hop, egim=.085 * yan - e * .9 * 1.0, ez=1 - .05 * can * (np.cos(2 * np.pi * v) * .5 + .5) + ez, don=don if abs(don) > .06 else .06, kol_sag=sag, el_sag=.35 * sag + .3 * np.sin(k * .5) * can, kol_sol=-.25 * can * (1 + np.sin(np.pi * v + 1)) - .4 * abs(e), el_sol=-.5 * can, by=bk * .8 + .10 * can * np.sin(2 * np.pi * v), cr=cr, ya=ya * .5 + .10 * can * np.sin(np.pi * v - .9), bacak=.32 * yan, renk=float(ss(250, 263, k)))
YZ = [(240, 'hapsu'), (253, 'kapali'), (259, 'normal'), (266, 'bak_sag'), (268, 'saskin'), (276, 'bak_sag'), (283, 'saskin'), (290, 'mutlu'), (304, 'normal'), (312, 'bak_sag'), (320, 'dikkat' if 0 else 'saskin'), (330, 'sasi'), (334, 'ha1'), (341, 'sasi'), (345, 'ha1'), (349, 'ha2'), (359, 'hapsu')]
class Perde:
    def __init__(s):
        s.P = parcalar(); s.T = tohum_tasvir(); s.S = [servi(0), servi(1)]; import json; s.yuzler = json.load(open(KOK + '/veri/yuzler.json')); s.atlas = cv2.imread(KOK + '/veri/yuz.png', 0).astype(np.float32) / 255; r = np.random.default_rng(1); Y, X = np.mgrid[:H, :W].astype(np.float32); s.X, s.Y = X, Y
        dok = .93 + .05 * np.sin(X * 1.9) * .5 + .05 * np.sin(Y * 1.9) * .5 + .05 * cv2.GaussianBlur(r.normal(size=(H, W)).astype(np.float32), (0, 0), 1.2) * 1.4; kir = cv2.resize(cv2.GaussianBlur(r.normal(size=(90, 160)).astype(np.float32), (0, 0), 3.), (W, H), interpolation=cv2.INTER_CUBIC); s.bez = (dok * (1 + .22 * kir))[..., None].astype(np.float32); s.yx = {}
    def yuzlu(s, ad):
        if ad not in s.yx:
            i = s.yuzler.index(ad); c = s.atlas[i // 4 * 1024:i // 4 * 1024 + 1024, i % 4 * 1024:i % 4 * 1024 + 1024]; q = 270 / 1024.; z = 1.075; M = np.float32([[q / z, 0, OX + (470 - 590) / z], [0, q / z, OY - 535 + (580 - 627) / z]]); m = np.clip(cv2.warpAffine(c, M, (CW, CH), flags=cv2.INTER_AREA) * 1.2, 0, 1); T, a = s.P['govde']; kz = np.clip(cv2.dilate(m, np.ones((3, 3))), 0, 1)[..., None]; s.yx[ad] = ((T * (1 - kz) + .006 * kz).astype(np.float32), a)
        return s.yx[ad]
    def isik(s, k):
        t = k / 30; tit = 1 + .035 * np.sin(t * 23) * np.sin(t * 7.1) + .03 * np.sin(t * 13.7 + 2) + .02 * np.sin(t * 41); cx, cy = 960 + 14 * np.sin(t * 5.1), 640 + 12 * np.sin(t * 6.3 + 1); r = np.hypot((s.X - cx) / 1.35, s.Y - cy); g = np.exp(-(r / 610) ** 2) * .80 + .30 * np.exp(-(r / 1100) ** 2); c = np.stack([g * 1.12, g ** 1.18 * .70, g ** 1.55 * .30], -1) * 1.45 * tit; return c.astype(np.float32) * s.bez
    def kuklalar(s, L, k):
        o = oyun(k); r = o['renk']; S = .760; yer = 1012.; bz = np.array([[S * o['don'], 0, 960 - OX * S * o['don'] + o['x']], [0, S, yer - OY * S], [0, 0, 1.]]); bs = np.array([[S * o['don'], 0, 0], [0, S, 0], [0, 0, 1]]); G = bz @ mat((OX, OY - 175), o['egim'], 1.) @ np.array([[1, 0, 0], [0, o['ez'], (1 - o['ez']) * OY], [0, 0, 1]]); G[1, 2] += o['y']; j = lambda ad, piv, a, ust=G: ust @ mat((OX + piv[0], OY - piv[1]), a)
        cb = 1.4 + 3.0 * abs(np.sin((k - 240) / 15 * np.pi)) * ss(258, 266, k) * .35
        B0 = bz.copy(); B0[1, 2] += o['y'] * .6
        for i, a in enumerate(('sol', 'sag')): bas(L, s.P['bacak_' + a], B0 @ mat((OX + (-62, 62)[i], OY - 176), o['bacak'] * (1 if i else -1) + (.12 if i else -.12) * abs(o['bacak'])), 1.2, r)
        for i, a in enumerate(('sol', 'sag')):
            M1 = j('k', ((-158, 158)[i], 394), o['kol_' + a]); 
            if i == 0: bas(L, s.P['kol_' + a], M1, 1.1, r); bas(L, s.P['el_' + a], M1 @ mat((OX - 186, OY - 322), o['el_' + a]), 1.4, r)
            else: s.Mel = M1 @ mat((OX + 186, OY - 322), o['el_' + a]); s.M1 = M1
        bas(L, s.P['yaprak_sol'], j('y', (-8, 655), o['ya']), 1.0, r); bas(L, s.P['yaprak_sag'], j('y', (0, 655), o['ya'] * 1.1 - .02), 1.0, r); bas(L, s.yuzlu(yuz_k(k)), G, .7, r); bas(L, s.P['kol_sag'], s.M1, .9, r); bas(L, s.P['el_sag'], s.Mel, 1.2, r)
        for a, y in (('sol', -1), ('sag', 1)): bas(L, s.P['biyik_' + a], j('b', (4, 436), y * o['by'] - o['cr'] * .6), .7, max(r, .0))
        # sopalar: tasvirden uzaklaştıkça bulanır
        def sopa(p, q, n=6, kal=7.):
            for i in range(n):
                a, b = i / n, (i + 1) / n; I = np.zeros((H // 2, W // 2), np.float32); f = lambda u: (int((p[0] + (q[0] - p[0]) * u) * 4), int((p[1] + (q[1] - p[1]) * u) * 4)); cv2.line(I, f(a), f(b + .02), .86 * (1 - .10 * i), int(kal / 2 + .5 + i * .35), cv2.LINE_AA, 3); I = cv2.GaussianBlur(I, (0, 0), .7 + 1.5 * i); L[...] *= 1 - cv2.resize(I, (W, H))[..., None] * r
        h = s.Mel @ np.array([OX + 208, OY - 212, 1]); g_ = G @ np.array([OX - 30, OY - 300, 1]); sopa(h, (h[0] * .75 + 360, 1180)); sopa(g_, (g_[0] - 70, 1200))
        # tohum kuklası
        if k > 304:
            v = (k - 312) / 7.; x = ara(k, [(306, 2080), (312, 1690, yav), (319, 1500), (326, 1330), (330, 985, hiz), (334, 1015), (341, 984), (348, 1002), (353, 978), (359, 976), (361, 1120), (372, 2300, hiz)]); y = ara(k, [(306, 330), (312, 300), (326, 300), (330, 668, hiz), (334, 640), (341, 668), (348, 642), (353, 664), (359, 664), (372, 60)]) - 60 * abs(np.sin(np.pi * np.clip(v, 0, 2.0))); a = ara(k, [(312, -.2), (319, .25), (326, -.25), (330, -.62, yav), (359, -.58), (372, -2.)]) + .05 * np.sin(k * .9); s2 = .62; M = np.array([[s2, 0, x - 260 * s2], [0, s2, y - 500 * s2], [0, 0, 1.]]) @ mat((260, 500), a); bas(L, s.T, M, 1.2, r); p = M @ np.array([260, 330, 1]); sopa(p, (p[0] + 420, 1190))
    def kare(s, k, n=3):
        L = np.zeros((H, W, 3), np.float32)
        for i in range(n): q = k + ((i + .5) / n - .5) * .5; I = s.isik(q); s.dekor(I, q); s.kuklalar(I, q); L += I / n
        return L
    def dekor(s, L, k):
        r = float(ss(254, 268, k)); a = us(252, 266, k)
        for i, x in enumerate((-20, 1500)): bas(L, s.S[i], np.array([[.86, 0, x + (i * 2 - 1) * 260 * (1 - a)], [0, .86, 178], [0, 0, 1.]]), 1.6, r)
def yuz_k(k):
    y = YZ[0][1]
    for a, b in YZ: y = b if k >= a else y
    return y
def kodla(L): return (np.clip(np.where(L / 1.25 <= .0031308, L / 1.25 * 12.92, 1.055 * np.clip(L / 1.25, 1e-9, None) ** (1 / 2.4) - .055), 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1]
if __name__ == '__main__':
    P = Perde(); od = KOK + '/cache/perde'; os.makedirs(od, exist_ok=True); a = sys.argv[1] if len(sys.argv) > 1 else '238-386'; L = []
    for q in a.split(','):
        b = q.split('-'); L += list(range(int(b[0]), int(b[-1]) + 1))
    for k in L:
        if os.path.exists(f'{od}/{k:04d}.png') and '--yeni' not in sys.argv: continue
        cv2.imwrite(f'{od}/{k:04d}.png', kodla(P.kare(k)), [cv2.IMWRITE_PNG_COMPRESSION, 2])
