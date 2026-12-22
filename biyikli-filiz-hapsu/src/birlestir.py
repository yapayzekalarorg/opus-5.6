"""Evren karelerini birleştirir: küre dalga geçişleri, ton, parıltı, bloom, tane. Çıktı: cache/<hedef>/NNNN.png ya da doğrudan MP4.
python src/birlestir.py --kaynak cache/taslak --kareler 0-899 --cikti cache/taslak.mp4 [--sayfa çıktı.jpg --sutun 6]"""
import sys, os, json, argparse, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, kurgu as K; from kare import *; from kurgu import ss, us, cl
KOK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); cv2.setNumThreads(4)
AYAR = dict(ev=(1.0, 1.22, .75), yun=(1.12, 1.36, 0), karagoz=(1.0, 1.2, 0), ebru=(1.05, 1.32, 0), neon=(1.0, 1.25, 0), hamur=(1.05, 1.28, 0), vitray=(1.0, 1.2, 0), teknik=(1., 1., 0))    # poz, doygunluk, Filiz parıltısı
GUC = dict(yun=1.55, ebru=1.38, hamur=1.36, ev=1.26, dongu=1.26, karagoz=1.26)
# dalga: başlangıç karesi, yeni evren, hız (birim/sn), kenar dili, merkez
DALGA = [(120, 'yun', 3.6, 'ilmek'), (480, 'neon', 3.4, 'sivi'), (600, 'hamur', 3.0, 'hamur'), (630, 'vitray', 1.9, 'cam'), (645, 'teknik', 1.75, 'cizgi'), (660, 'yun', 1.7, 'ilmek'), (690, 'ev', 3.3, 'isik'), (870, 'hamur', 3.6, 'hamur'), (876, 'vitray', 3.7, 'cam'), (882, 'teknik', 3.8, 'cizgi'), (888, 'dongu', 7.8, 'isik')]
BURUN = np.array([.004, -.18, .40]); AGIZ_B = np.array([K.BEBEK['x'], -K.BEBEK['z'] - .05, .13])
def taban_evren(k):
    if k < 120: return 'ev'
    if k < 257: return 'yun'
    if k < 361: return 'karagoz'
    if k < 480: return 'ebru'
    if k < 600: return 'neon'
    return 'ev'
_n = {}
def gurultu(h, w, sc, seed=0):
    a = (h, w, sc, seed)
    if a not in _n: r = np.random.default_rng(seed); _n[a] = cv2.resize(r.random((int(h / sc) + 3, int(w / sc) + 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    return _n[a]
def ton(ad, L): p, d, g = AYAR['ev' if ad == 'dongu' else ad]; return p, d, g
class Kare:
    def __init__(s, kay, ad, k):
        q = k - 900 if ad == 'dongu' else k; p = f'{kay}/{ad}/{q + (1000 if q < 0 else 0):04d}.exr'; e = oku(p); s.ad = ad; po, do, pg = ton(ad, None); m = np.clip(e['filiz'], 0, 1)
        x = e['rgb']; b = bloom(x, .9 if ad == 'neon' else 1.6) * (.16 if ad == 'neon' else .05); y = agx(x + b, po, do, GUC.get(ad, 1.18))
        if pg: M = m[..., None]; y = y * (1 - M) + srgb(x) * M + parilti(m) * pg
        s.y = np.clip(y, 0, 1).astype(np.float32); s.h, s.w = s.y.shape[:2]; J = json.load(open(p[:-4] + '.json')); s.M = np.array(J['M']); s.f = J['lens'] / 36.; z = np.minimum(e['Depth'], 200.); s.D = None; s.z = cv2.medianBlur(z.astype(np.float32), 5 if z.shape[0] > 500 else 3)
    def uzak(s, c):
        """Her pikselin dünyadaki noktasının merkeze uzaklığı (sıkıştırılmış)"""
        X, Y = np.meshgrid((np.arange(s.w) + .5) / s.w - .5, (.5 - (np.arange(s.h) + .5) / s.h) * s.h / s.w); d = np.stack([X / s.f, Y / s.f, -np.ones_like(X)], -1); z = np.minimum(s.z, 60.)[..., None]; P = (d * z) @ s.M[:3, :3].T + s.M[:3, 3]; r = np.linalg.norm(P - c, axis=-1); r = 2.6 * (1 - np.exp(-r / 2.6)); ex, ey = s.ekran(c); Y_, X_ = np.mgrid[:s.h, :s.w]; Rn = np.hypot(X_ - ex, Y_ - ey) / s.h; u = ss(1.05, 2.0, r); r = r * (1 - u) + (1.30 + 1.0 * Rn) * u; return cv2.medianBlur(r.astype(np.float32), 5)
    def ekran(s, c): q = (c - s.M[:3, 3]) @ s.M[:3, :3]; return (q[0] / -q[2] * s.f + .5) * s.w, (.5 * s.h / s.w - q[1] / -q[2] * s.f) * s.w
def bloom(x, e):
    m = x.max(-1, keepdims=True); y = np.minimum(x, 40) * np.clip(m - e, 0, None) / np.maximum(m, 1e-4); h, w = y.shape[:2]; o = 0; a = cv2.resize(y, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    for i, s in enumerate((2, 5, 12, 26)): o = o + cv2.GaussianBlur(a, (0, 0), s * h / 1080 * 1.0)
    return cv2.resize(o / 4 * 4, (w, h))
def dalgala(A, B, k, T, v, dil, c):
    """A üstüne B'yi merkezden yayılan küre içinde göster"""
    u = (k - T + .5) / 30.; r = v * u; h, w = A.shape[:2]; S = h / 1080.; Da = c['Da']; Db = c['Db']; n = (gurultu(h, w, 60 * S, 1) - .5) * .5 + (gurultu(h, w, 24 * S, 2) - .5) * .25; ex, ey = c['m']; Y, X = np.mgrid[:h, :w].astype(np.float32); dx, dy = X - ex, Y - ey; R_ = np.hypot(dx, dy) + 1e-3
    if dil in ('ilmek', 'cam'):                                  # dalga hücre hücre ilerler
        if dil == 'ilmek': gx, gy = 21 * S, 17 * S; ix = np.floor(X / gx); iy = np.floor((Y + abs((X / gx) % 1 - .5) * gy * 1.1) / gy); cx, cy = (ix + .5) * gx, (iy + .2) * gy; hs = np.modf(np.sin(ix * 12.9898 + iy * 78.233) * 43758.5453)[0]; V_ = None
        else: L = c['vor'] if 'vor' in c else vor(h, w, S); lab, ke, Cn, hs0 = L; cx, cy = Cn[lab, 0], Cn[lab, 1]; hs = hs0[lab]
        q = lambda D: cv2.remap(D, np.clip(cx, 0, w - 1).astype(np.float32), np.clip(cy, 0, h - 1).astype(np.float32), cv2.INTER_NEAREST); Da2 = np.minimum(q(Da), Da + .12) + hs * .07; Db2 = np.minimum(q(Db), Db + .12) + hs * .07
    else: a = dict(sivi=.10, hamur=.13, isik=.10, cizgi=0.)[dil] * (1 - np.clip((r - 1.5) / .8, 0, 1) * .8); Da2, Db2 = Da + n * a, Db + n * a
    fw = .012 if dil in ('ilmek', 'cam', 'cizgi') else .03; mb = np.clip((r - Db2) / fw + .5, 0, 1); ma = np.clip((r - Da2) / fw + .5, 0, 1); on = (c['za'] < c['zb'] - .02).astype(np.float32); m = mb * (1 - on * (1 - ma)); kd = np.where(m > .5, Db2, Da2); t = kd - r                     # t<0 içeride
    if dil != 'cizgi':                                           # dalganın önünde kırılma
        g = np.exp(-((t - .02) / .07) ** 2) * (17 if dil == 'sivi' else 9) * S * np.exp(-u * 1.2); mx, my = (X - dx / R_ * g).astype(np.float32), (Y - dy / R_ * g).astype(np.float32); A = cv2.remap(A, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); B = cv2.remap(B, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    M = m[..., None]; O = A * (1 - M) + B * M; ic = np.exp(-np.clip(-t, 0, 9) / .10) * (t < 0); dis = np.exp(-np.clip(t, 0, 9) / .035) * (t >= 0)
    if dil == 'ilmek':
        gx, gy = 21 * S, 17 * S; fx = (X / gx) % 1 - .5; fy = ((Y + abs(fx) * gy * 1.1) / gy) % 1; ip = np.clip(1 - abs(fy - .5) * 2.0, 0, 1) ** .6 * np.clip(1 - abs(abs(fx) - .25) * 4., 0, 1) ** .5; bant = np.clip(1 + t / .26, 0, 1) * (t < 0); yn = cv2.GaussianBlur(O, (0, 0), 7 * S); rn = np.where(((iy + ix * 0) % 3 < 1)[..., None], np.float32([.93, .36, .27]), np.where((iy % 3 < 2)[..., None], np.float32([.97, .72, .25]), np.float32([.98, .92, .80]))); uc = np.clip(1 + t / .09, 0, 1)[..., None] * (t < 0)[..., None]; yn = yn * (1 - uc * .85) + rn * uc * .85; O = O * (1 - (bant * .9)[..., None]) + (yn * (.30 + .95 * ip[..., None]) + .06 * ip[..., None]) * (bant * .9)[..., None]
    elif dil == 'cam':
        ke = L[1]; bant = np.clip(1 + t / .30, 0, 1) * (t < 0); O = O * (1 - (ke * np.maximum(bant, .0))[..., None]); pr = np.clip(1 - abs(t + .02) / .05, 0, 1) * (.35 + .65 * np.modf(abs(hs) * 7.)[0]); O = O + pr[..., None] * np.float32([1., .92, .72]) * .75 * (1 - ke[..., None])
    elif dil == 'sivi': O = O + (ic * .30 + np.exp(-(t / .012) ** 2) * .55)[..., None] * np.float32([.75, .92, 1.]); O *= (1 - .35 * np.exp(-((t + .05) / .03) ** 2))[..., None]
    elif dil == 'hamur':
        q = np.exp(-((t + .035) / .032) ** 2); gr = cv2.GaussianBlur(t.astype(np.float32), (0, 0), 3 * S); gx_ = cv2.Sobel(gr, cv2.CV_32F, 1, 0, ksize=3); gy_ = cv2.Sobel(gr, cv2.CV_32F, 0, 1, ksize=3); nm = np.hypot(gx_, gy_) + 1e-5; yon = np.clip(-(gx_ * -.5 + gy_ * -.85) / nm, -1, 1) * np.clip(-(t + .035) / .03, -1, 1); rn = np.float32(c.get('renk', (.98, .55, .30))); H_ = np.clip(np.clip(1.6 - abs(t + .035) / .035 * 1.1, 0, 1) * 1.5, 0, 1)[..., None]; O = O * (1 - H_) + np.clip(rn * (.82 + .30 * yon[..., None]) + .06 * (gurultu(h, w, 5 * S, 5) - .5)[..., None], 0, 1) * H_
    elif dil == 'cizgi':
        cz = np.exp(-(t / .0045) ** 2) + .6 * np.exp(-((t + .05) / .003) ** 2) + .5 * np.exp(-((t - .04) / .003) ** 2); a = np.arctan2(dy, dx); tk = (np.cos(a * 72) > .94) * (t > -.05) * (t < 0) * .8 + (np.cos(a * 12) > .997) * (abs(t) < .09) * .9; O = O + np.clip(cz + tk, 0, 1)[..., None] * (np.float32([.90, .96, 1.]) - O) * .95
    elif dil == 'isik': O = O + (ic * .42 + dis * .55)[..., None] * np.float32([1., .84, .52]) * (1.15 - .5 * min(u * 2, 1)) * (1 - O * .55)
    return np.clip(O, 0, 1.2).astype(np.float32)
_v = {}
def vor(h, w, S):
    if (h, w) in _v: return _v[(h, w)]
    r = np.random.default_rng(5); n = 330; P = r.random((n, 2)) * [w, h]
    for _ in range(4):
        s = cv2.Subdiv2D((-9, -9, w + 18, h + 18)); [s.insert((float(a), float(b))) for a, b in P]; F = s.getVoronoiFacetList([])[0]; P = np.array([np.clip(f.mean(0), 0, [w - 1, h - 1]) for f in F])
    lab = np.zeros((h, w), np.int32); s = cv2.Subdiv2D((-9, -9, w + 18, h + 18)); [s.insert((float(a), float(b))) for a, b in P]; F, C = s.getVoronoiFacetList([]); ke = np.zeros((h, w), np.uint8)
    for i, f in enumerate(F): cv2.fillConvexPoly(lab, np.int32(np.round(f)), i)
    [cv2.polylines(ke, [np.int32(f * 8)], True, 255, max(1, int(round(5 * S))), cv2.LINE_AA, 3) for f in F]; _v[(h, w)] = (lab, ke.astype(np.float32) / 255, np.array(C), r.random(len(F)).astype(np.float32)); return _v[(h, w)]
def puskur(O, k, T, m, renk, g=1., S=1.):
    """Hapşırığın püskürttüğü zerreler: burundan izleyiciye doğru"""
    u = (k - T) / 30.
    if not 0 <= u < .75: return O
    r = np.random.default_rng(T); n = int(150 * g); a = r.random(n) * 6.283; v = r.random(n) ** .6; z = 1 - .9 * v * (1 - np.exp(-4.2 * u)) * .98; al = np.clip(1.25 - u / .6, 0, 1); I = np.zeros_like(O); A = np.zeros(O.shape[:2], np.float32)
    for i in range(n):
        d = lambda t: (lambda q: (.045 + .34 * v[i]) * q * 820 * S / max(1 - .90 * v[i] * q, .08))(1 - np.exp(-4.2 * max(t, 0))); R0, R1 = d(u - .014), d(u + .002); p0, p1 = [(m[0] + R * np.cos(a[i]) * 1.15, m[1] + R * np.sin(a[i]) * .85 + 160 * S * u * u) for R in (R0, R1)]; ka = max(1, int(round((1.1 + 2.6 * r.random()) * S / max(z[i], .25)))); c = renk[i % len(renk)]; cv2.line(I, tuple(int(q * 8) for q in p0), tuple(int(q * 8) for q in p1), tuple(float(q) for q in c), ka, cv2.LINE_AA, 3); cv2.line(A, tuple(int(q * 8) for q in p0), tuple(int(q * 8) for q in p1), 1., ka, cv2.LINE_AA, 3)
    A = (cv2.GaussianBlur(A, (0, 0), .8 * S) * al * .85)[..., None]; I = cv2.GaussianBlur(I, (0, 0), .8 * S) * al * .85; return O * (1 - A) + I
PR = dict(ev=[(.82, 1, .90), (1, .96, .80), (.45, .95, .72)], yun=[(.95, .88, .78), (.90, .45, .36), (.94, .72, .30)], karagoz=[(.35, .20, .08), (.55, .32, .12)], ebru=[(.10, .57, .61), (.84, .25, .19), (.93, .68, .23), (.95, .92, .85)], neon=[(1, .6, .25), (.3, 1., .6), (1, .3, .45)], hamur=[(.98, .75, .36), (.92, .30, .38), (.3, .85, .6)], vitray=[(1, .85, .4), (.5, .9, 1), (1, .5, .4)], teknik=[(.9, .95, 1), (.4, .95, .75)])
def kare(kay, k):
    ad = taban_evren(k); ak = [d for d in DALGA if d[0] <= k and k - d[0] < 62 and (d[0] >= 600 or k - d[0] < 26) and not (600 <= d[0] < 690 and k >= 722)]
    if 600 <= k < 690: tb = [d for d in DALGA if 600 <= d[0] <= k]; ilk = 'neon'; L = tb
    elif 690 <= k < 722: ilk = 'neon'; L = [d for d in DALGA if 600 <= d[0] <= 690]
    elif k >= 870: ilk = 'ev'; L = [d for d in DALGA if 870 <= d[0] <= k]
    elif 120 <= k < 146: ilk = 'ev'; L = [DALGA[0]]
    elif 480 <= k < 504: ilk = 'ebru'; L = [DALGA[1]]
    else: ilk = ad; L = []
    # tamamen örtülen alt katmanları atla
    son = [i for i, d in enumerate(L) if d[2] * (k - d[0]) / 30 > 2.72]; 
    if son: ilk = L[son[-1]][1]; L = L[son[-1] + 1:]
    A = Kare(kay, ilk, k); O = A.y; za = A.z; c0 = AGIZ_B if k >= 870 else BURUN
    if ilk == 'yun' and 246 <= k < 257 and os.path.exists(f'{kay}/karagoz/{k:04d}.exr'): m = float(ss(244.5, 256, k)); O = O * (1 - m) + Kare(kay, 'karagoz', k).y * m
    m = A.ekran(c0); Da = None
    for i, (T, yeni, v, dil) in enumerate(L):
        B = Kare(kay, yeni, k)
        if yeni == 'dongu': B.M, B.f, B.z = A.M, A.f, za
        Da = A.uzak(c0) if Da is None else Da; Db = B.uzak(c0); O = dalgala(O, B.y, k, T, v, dil, dict(Da=Da, Db=Db, za=za, zb=B.z, m=m, renk=(.98, .62, .20))); Da, za, A = np.where(v * (k - T + .5) / 30 > Db, Db, Da), np.where(v * (k - T + .5) / 30 > Db, B.z, za), B
    S = O.shape[0] / 1080.
    for T in (120, 240, 360, 480, 600, 630, 645, 660, 690):
        if T <= k < T + 23: q = {120: 'ev', 240: 'yun', 360: 'karagoz', 480: 'ebru', 600: 'neon', 630: 'hamur', 645: 'vitray', 660: 'teknik', 690: 'yun'}[T]; O = puskur(O, k, T, m, PR[q], 1.3 if T == 690 else 1. if T < 600 else .6, S)
    if 870 <= k < 886: O = puskur(O, k, 870, m, PR['ev'], .5, S * .55)
    # renk sapması ve sarsıntı ışığı
    g = max([0.] + [np.exp(-(k - T) / 2.6) * w for T, w in ((120, 1), (240, .8), (360, .8), (480, 1), (600, 1.2), (630, .6), (645, .5), (660, .5), (690, 1.5), (870, .9)) if T <= k < T + 14])
    if g > .03:
        h, w = O.shape[:2]; q = 1 + .0065 * g; f = lambda z: cv2.warpAffine(O, np.float32([[z, 0, m[0] * (1 - z)], [0, z, m[1] * (1 - z)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); O = np.stack([f(q)[..., 0], O[..., 1], f(2 - q)[..., 2]], -1)
    h, w = O.shape[:2]; Y, X = np.mgrid[:h, :w]; r2 = ((X / w - .5) ** 2 + ((Y / h - .5) * .8) ** 2); O = O * (1 - .30 * ss(.10, .46, r2))[..., None]; rg = np.random.default_rng(k); O = O + cv2.GaussianBlur(rg.normal(size=(h, w)).astype(np.float32), (0, 0), .55 * max(S, .6))[..., None] * .012 * (1 - .4 * O); return (np.clip(O, 0, 1) * 255 + rg.random((h, w, 1))).clip(0, 255).astype(np.uint8)
def ayikla(a):
    L = []
    for q in a.split(','): b = q.split('/'); x = [int(v) for v in b[0].split('-')]; L += list(range(x[0], x[-1] + 1, int(b[1]) if len(b) > 1 else 1))
    return L
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); A = ap.add_argument; A('--kaynak', default='cache/kare'); A('--kareler', default='0-899'); A('--cikti'); A('--sayfa'); A('--sutun', type=int, default=5); A('--gen', type=int, default=2000); A('--ses', default='cache/ses.wav'); A('--taslak', action='store_true'); a = ap.parse_args(); os.chdir(KOK); L = ayikla(a.kareler)
    if a.sayfa:
        T = []
        for k in L: I = np.ascontiguousarray(kare(a.kaynak, k)[..., ::-1]); w = a.gen // a.sutun; I = cv2.resize(I, (w, w * 9 // 16), interpolation=cv2.INTER_AREA); cv2.putText(I, str(k), (6, 18), 0, .5, (255, 255, 255), 2, cv2.LINE_AA); T.append(I)
        while len(T) % a.sutun: T.append(T[0] * 0)
        cv2.imwrite(a.sayfa, np.vstack([np.hstack(T[i:i + a.sutun]) for i in range(0, len(T), a.sutun)]), [1, 92]); sys.exit()
    p = None; g = a.cikti[:-4] + '.gecici.mp4'
    for i, k in enumerate(L):
        I = kare(a.kaynak, k)
        if p is None:
            h, w = I.shape[:2]; V = ['-c:v', 'libx264', '-preset', 'veryfast' if a.taslak else 'slow', '-crf', '20' if a.taslak else '15', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-bf', '2', '-g', '30', '-threads', '4']
            p = subprocess.Popen(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '30', '-i', '-', *(['-i', a.ses, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000'] if os.path.exists(a.ses) else []), '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', *V, '-t', str(len(L) / 30), '-movflags', '+faststart', g], stdin=subprocess.PIPE)
        p.stdin.write(I.tobytes()); i % 60 == 0 and print(k, flush=True)
    p.stdin.close(); r = p.wait(); r and sys.exit(r); os.replace(g, a.cikti); print('yazildi', a.cikti, os.path.getsize(a.cikti) // 1024, 'KB')
