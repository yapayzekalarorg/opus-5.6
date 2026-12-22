"""EBRU: boya damlalarının sınırları çokgen olarak tutulur; damla, tarak ve girdap işlemleri köşeleri matematikle iter (alan korunur).
python src/ebru2d.py  -> cache/ebru/y_NNNN.jpg (yakın, ±2.2 birim, 4096) ve u_NNNN.jpg (uzak, ±9, 2048), dalga için olay listesi kurgu'dan"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kurgu as K
KOK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); cv2.setNumThreads(3)
C = dict(l=(24, 44, 92), t=(18, 146, 156), k=(214, 62, 48), h=(236, 172, 58), b=(244, 236, 216), g=(120, 196, 190), m=(74, 22, 58), s=(14, 20, 34))
R = np.random.default_rng(2026)
class Tekne:
    def __init__(s): s.P = []; s.renk = []; s.n = []; s.V = np.zeros((0, 2)); s.alan = None; s.D = np.zeros((0, 2)); s.dn = 0
    def damla(s, c, r, renk, ekle=True, n=None):
        c = np.asarray(c, float)
        if len(s.V): d = s.V - c; q = (d * d).sum(1) + 1e-9; s.V = c + d * np.sqrt(1 + r * r / q)[:, None]
        if s.alan is not None:
            if len(s.D): d = s.D - c; s.D = c + d * np.sqrt(1 + r * r / ((d * d).sum(1) + 1e-9))[:, None]
            a = np.linspace(0, 2 * np.pi, 300, endpoint=False); s.D = np.concatenate([s.D, c + r * np.stack([np.cos(a), np.sin(a)], 1)]); s.dn += 1
            s.alan_it(lambda X: (lambda d, q: c + d * np.sqrt(np.maximum(1 - r * r / q, 0))[..., None])(X - c, ((X - c) ** 2).sum(-1) + 1e-9))
        if ekle: n = n or int(np.clip(r * 700, 60, 420)); a = np.linspace(0, 2 * np.pi, n, endpoint=False); s.V = np.concatenate([s.V, c + r * np.stack([np.cos(a), np.sin(a)], 1)]); s.n.append(n); s.renk.append(renk)
    def it(s, f): s.V = s.V + f(s.V)                             # küçük yer değiştirme
    def cek(s, c, d, sig): c = np.asarray(c); d = np.asarray(d); f = lambda V: d * np.exp(-((V - c) ** 2).sum(-1) / (2 * sig * sig))[..., None]; s.it(f); s.alan is not None and s.alan_it(lambda X: X - f(X))
    def burgu(s, c, a, sig):
        c = np.asarray(c)
        def f(V, g=1): d = V - c; q = g * a * np.exp(-((d ** 2).sum(-1) / (2 * sig * sig)) ** .8); co, si = np.cos(q), np.sin(q); return c + np.stack([d[..., 0] * co - d[..., 1] * si, d[..., 0] * si + d[..., 1] * co], -1)
        s.V = f(s.V); s.D = f(s.D) if len(s.D) else s.D; s.alan is not None and s.alan_it(lambda X: f(X, -1))
    def alan_kur(s, n=1400, e=2.3): x = (np.arange(n) + .5) / n * 2 * e - e; s.e, s.na = e, n; X, Y = np.meshgrid(x, x); s.XY = np.stack([X, Y], -1); s.alan = s.XY.astype(np.float32).copy()
    def alan_it(s, ters, ort=None): X = ters(s.XY); p = ((X + s.e) / (2 * s.e) * s.na - .5).astype(np.float32); s.alan = cv2.remap(s.alan, p[..., 0], p[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); (ort is not None) and s.alan.__setitem__(ort(s.XY), 99.)
    def incelt(s, mx):
        """Uzayan kenarlara köşe ekle"""
        o, i = [], 0
        for k, n in enumerate(s.n):
            p = s.V[i:i + n]; i += n; yk = abs(p).min(0).max() < 2.6; d = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1)
            if d.max() > mx and n < 9000 and yk: m = np.clip(np.ceil(d / mx), 1, 6).astype(int); j = np.repeat(np.arange(n), m); u = np.concatenate([np.arange(q) / q for q in m]); p = p[j] * (1 - u[:, None]) + np.roll(p, -1, 0)[j] * u[:, None]; s.n[k] = len(p)
            o.append(p)
        s.V = np.concatenate(o)
    def ciz(s, N, e, bas=0, son=None, I=None):
        I = np.full((N, N, 3), C['b'][::-1], np.uint8) if I is None else I; q = np.round((s.V + e) / (2 * e) * N * 16).astype(np.int64); q = np.clip(q, -N * 32, N * 48).astype(np.int32); i = 0
        for k, n in enumerate(s.n):
            p = q[i:i + n]; i += n
            if k < bas or (son is not None and k >= son): continue
            a, b = p.min(0), p.max(0)
            if a[0] > N * 16 or a[1] > N * 16 or b[0] < 0 or b[1] < 0: continue
            cv2.fillPoly(I, [p], tuple(int(v) for v in C[s.renk[k]][::-1]), cv2.LINE_AA, 4)
        return I
def kur():
    s = Tekne(); say = 520
    for i in range(say):
        f = i / say; e = 9.5 if i % 3 == 0 else 3.2; c = R.uniform(-e, e, 2); r = (.55 if e > 5 else .30) * (1.35 - .95 * f) * R.uniform(.6, 1.3); s.damla(c, r, 'lltkbhgbslmbt'[R.integers(13)])
        if R.random() < .5: s.damla(c, r * .62, 'bhkgb'[R.integers(5)])
    for j, x in enumerate(np.linspace(-9, 9, 26)):                                                          # gelgit: ters yönlü tarama
        for y in np.linspace(-9, 9, 46): s.it(lambda V, y=y, x=x, g=(1 if j % 2 else -1): np.stack([0 * V[:, 0], g * .040 * np.exp(-((V[:, 0] - x) / .30) ** 2 / 2) * np.exp(-((V[:, 1] - y) / .5) ** 2)], 1))
    s.incelt(.05); return s
ILK, SON = 356, 506
def adim(s, k, ek):
    """k karesindeki işlemler. Çizim uzayı: x sağ, y izleyiciye (z)"""
    if 361 <= k <= 387:                                          # perdenin üstüne damlalar yağar
        n = 1 if k < 366 else 3
        for i in range(n):
            a = R.random() * 6.28; rr = (.95 if k < 372 else .75) * np.sqrt(R.random()) + (.0 if k > 366 else .25); c = np.array([np.cos(a) * rr * 1.15, np.sin(a) * rr * .62]); r = R.uniform(.11, .20) * (1 + .5 * (k > 372)); q = 'ltkhlbgtl'[R.integers(9)]; ek.append([k, c, r, q, 0.])
        s.burgu((0, 0), .035 * (k - 360) / 10, .75)
    for d in ek:                                                 # damla dört karede açılır
        u0 = K.cl((k - 1 - d[0]) / 4); u1 = K.cl((k - d[0]) / 4); A = d[2] ** 2 * (1 - (1 - u1) ** 2); dA = A - d[4]
        if dA > 1e-7: s.damla(d[1], np.sqrt(dA), d[3], ekle=d[4] == 0, n=300); d[4] = A
    if k == 392:
        for r, q in ((.34, 'l'), (.24, 'b'), (.17, 't'), (.10, 'b')): s.damla((0, 0), r, q, n=420)
    if 401 <= k <= 447:                                          # ayağın çektiği çizgi
        m = 14; T = np.linspace(k - 1, k, m + 1); q = np.array([(lambda y: (y[0], y[2]))(K.yol(max(t, 401.01))) for t in T])
        for a, b in zip(q, q[1:]): s.cek((a + b) / 2, (b - a) * 1.05, .062); 
        for a, b in zip(q[::2], q[2::2]):
            d = b - a; n_ = np.array([-d[1], d[0]]); n_ /= np.linalg.norm(n_) + 1e-9
            for g in (-1, 1): s.cek((a + b) / 2 + n_ * .20 * g, -d * .30, .07)
    if 438 <= k <= 466: w = float(K.us(438, 463, k) - K.us(438, 463, k - 1)); [s.burgu((0, 0), -w * 11. / 3, .42) for _ in range(3)]
    if k > 466: s.burgu((0, 0), -.02 * np.exp(-(k - 466) / 12), .5)
    if k in (463,): s.damla((0, .02), .05, 'b', n=200)
if __name__ == '__main__':
    od = KOK + '/cache/ebru'; os.makedirs(od, exist_ok=True); s = kur(); s.incelt(.014); n0 = len(s.n); s.alan_kur(); ek = []; ist = None
    if len(sys.argv) > 1: ist = {int(x) for x in sys.argv[1].split(',')}
    # Filiz'in üstündeki nane tonlu ebru
    if not os.path.exists(KOK + '/veri/desen.png'):
        eski = dict(C); C.update(l=(20, 178, 122), t=(46, 211, 183), k=(12, 122, 96), h=(140, 240, 196), b=(222, 250, 232), g=(55, 208, 150), m=(8, 92, 84), s=(30, 160, 130)); q = Tekne()
        for i in range(330): c = R.uniform(-1.15, 1.15, 2); q.damla(c, .15 * (1.3 - .9 * i / 330) * R.uniform(.6, 1.3), 'gltghgktbgl'[R.integers(11)], n=160)
        for j, x in enumerate(np.linspace(-1, 1, 15)):
            for y in np.linspace(-1, 1, 30): q.it(lambda V, y=y, x=x, g=(1 if j % 2 else -1): np.stack([0 * V[:, 0], g * .020 * np.exp(-((V[:, 0] - x) / .05) ** 2 / 2) * np.exp(-((V[:, 1] - y) / .06) ** 2)], 1))
        cv2.imwrite(KOK + '/veri/desen.png', cv2.resize(q.ciz(4096, 1.), (2048, 2048), interpolation=cv2.INTER_AREA)); C.update(eski)
    N = 4096; e = 2.2; Pf = KOK + '/cache/perde/0360.png'; Pi = cv2.imread(Pf if os.path.exists(Pf) else KOK + '/cache/perde/0358.png'); gen = 2.196
    ger = [k for k in range(ILK, SON + 1) if (ist is None or k in ist) and not (os.path.exists(f'{od}/y_{k:04d}.jpg') and os.path.exists(f'{od}/u_{k:04d}.jpg'))]
    for k in range(ILK, (ger or [ILK])[-1] + 1):
        adim(s, k, ek)
        if k % 2 == 0: s.incelt(.014)
        if (ist and k not in ist) or (os.path.exists(f'{od}/y_{k:04d}.jpg') and os.path.exists(f'{od}/u_{k:04d}.jpg')): continue
        if k > 395 and s.alan is not None: s.alan = None
        ku = lambda J: cv2.resize(J, (N, N), interpolation=cv2.INTER_AREA); cift = k < 396; I = ku(s.ciz(2 * N, e, 0, n0)) if cift else s.ciz(N, e, 0, n0)
        if k < 396:                                              # perde görüntüsü boya gibi sürüklenir
            A = cv2.resize(s.alan, (N, N), interpolation=cv2.INTER_LINEAR); mx = ((A[..., 0] / gen + .5) * 1920 - .5).astype(np.float32); my = ((A[..., 1] / gen * 16 / 9 + .5) * 1080 - .5).astype(np.float32); Q = cv2.remap(Pi, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); kn = np.minimum(np.minimum(mx, 1919 - mx), np.minimum(my, 1079 - my)); M = np.clip(kn / 1.2 + .5, 0, 1); dl = np.zeros((2 * N, 2 * N), np.uint8); q = np.round((s.D + e) / (2 * e) * 2 * N * 16).astype(np.int32); [cv2.fillPoly(dl, [q[j * 300:j * 300 + 300]], 255, cv2.LINE_AA, 4) for j in range(s.dn)]; M = (M * (1 - ku(dl).astype(np.float32) / 255) * (1 - float(K.ss(381, 395, k))))[..., None]; I = np.ascontiguousarray((Q * M + I * (1 - M) + .5).astype(np.uint8))
        # yeni damlalar perdenin üstüne
        I = ku(s.ciz(2 * N, e, n0, None, cv2.resize(I, (2 * N, 2 * N), interpolation=cv2.INTER_NEAREST))) if cift else s.ciz(N, e, n0, None, I); cv2.imwrite(f'{od}/y_{k:04d}.jpg', I, [cv2.IMWRITE_JPEG_QUALITY, 94]); U = s.ciz(4096, 9., 0, None); cv2.imwrite(f'{od}/u_{k:04d}.jpg', cv2.resize(U, (2048, 2048), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93]); print(k, len(s.n), len(s.V), flush=True)
