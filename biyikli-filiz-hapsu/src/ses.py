"""Müzik ve efektler: numpy ile sentez. Tek ezgi her evrende o evrenin çalgısıyla ve makamıyla çalınır. python src/ses.py -> cache/ses.wav"""
import json, os, numpy as np, wave
from scipy.signal import sosfilt, butter, fftconvolve, lfilter, sosfiltfilt, resample_poly
KOK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); Z = json.load(open(KOK + '/src/zaman.json', encoding='utf8')); SR = 48000; N = SR * 30; BT = .5; R = np.random.default_rng(1923); f2 = lambda k: k / 30.
mz = lambda n: 440. * 2 ** ((n - 69) / 12); ts = lambda d: np.arange(int(d * SR)) / SR
def bp(x, a, b, o=2): return sosfilt(butter(o, [a / (SR / 2), min(b / (SR / 2), .98)], 'band', output='sos'), x)
def lp(x, a, o=2): return sosfilt(butter(o, min(a / (SR / 2), .98), output='sos'), x)
def hp(x, a, o=2): return sosfilt(butter(o, a / (SR / 2), 'high', output='sos'), x)
def zarf(t, a, d, s=0., r=.02, L=None): L = t[-1] if L is None else L; return np.minimum(t / max(a, 1e-4), 1) * (s + (1 - s) * np.exp(-np.maximum(t - a, 0) / d)) * np.clip((L - t) / r, 0, 1)
class Hat:
    """Stereo kanal"""
    def __init__(s): s.b = np.zeros((N + SR * 3, 2))
    def koy(s, x, t, g=1., pan=0.):
        i = int(round(t * SR)); x = np.asarray(x) * g
        if i < 0: x = x[-i:]; i = 0
        x = x[:max(0, len(s.b) - i)]; a = (pan + 1) * np.pi / 4; s.b[i:i + len(x), 0] += x * np.cos(a) * 1.414; s.b[i:i + len(x), 1] += x * np.sin(a) * 1.414
def yanki(x, sn=1.4, par=.35, on=.012, kes=5200):
    n = int(sn * 1.5 * SR); q = np.stack([lp(R.normal(size=n), kes) for _ in (0, 1)], 1) * np.exp(-np.arange(n) / SR * 6.9 / sn)[:, None]; q /= np.sqrt((q ** 2).sum(0)); o = int(on * SR); y = np.stack([fftconvolve(x[:, i], q[:, i])[:len(x)] for i in (0, 1)], 1); y = np.roll(y, o, 0); y[:o] = 0; return x + y * par
# ---- çalgılar
def tel(n, d=1.2, par=.5, sert=.5, yer=.18):
    """Karplus-Strong tel"""
    f = mz(n); P = SR / f - .5; m = int(P); fr = P - m; e = lp(R.uniform(-1, 1, m), 1500 + 9000 * sert, 1); e -= np.roll(e, int(m * yer)); L = int(d * SR); x = np.zeros(L); x[:m] = e; g = .5 ** (1 / (f * d * .55)); b = np.zeros(m + 3); b[0] = 1; a = np.zeros(m + 3); a[0] = 1; s = .5 - .42 * par; a[m] -= g * (1 - s) * (1 - fr); a[m + 1] -= g * ((1 - s) * fr + s * (1 - fr)); a[m + 2] -= g * s * fr; y = lfilter([1], a, x); return y / (abs(y).max() + 1e-9) * zarf(ts(d), .001, d, 1., .05)[:L]
def kalimba(n, d=1.5): t = ts(d); f = mz(n); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2) + .35 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 16) + .18 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 7) + .08 * R.normal(size=len(t)) * np.exp(-t * 160)) * zarf(t, .002, 9, 1.)
def nefesli(P, tur='ney', vib=.006):
    """P: [(nota, süre)] kaydırmalı tek nefes. ney: soluklu; zurna: parlak, genizden"""
    d = sum(p[1] for p in P); t = ts(d + .12); f = np.zeros(len(t)); a = np.zeros(len(t)); c = 0
    for n, s in P: i = slice(int(c * SR), None); f[i] = mz(n); c += s
    f = np.exp(lfilter([1 - np.exp(-1 / (SR * .016))], [1, -np.exp(-1 / (SR * .016))], np.log(f / f[0]))) * f[0]; c = 0
    for n, s in P: i0, i1 = int(c * SR), int((c + s) * SR); q = np.arange(i1 - i0) / SR; a[i0:i1] = np.minimum(q / .03, 1) * (.72 + .28 * np.minimum(q / .1, 1)) * np.clip((s - q) / .035 + .55, .55, 1); c += s
    a[int(d * SR):] = 0; a = lp(a, 38, 1); v = 1 + vib * np.sin(2 * np.pi * 5.6 * t) * np.minimum(t / .25, 1); ph = 2 * np.pi * np.cumsum(f * v) / SR
    if tur == 'ney': y = np.sin(ph) + .42 * np.sin(2 * ph + .3) + .20 * np.sin(3 * ph) + .07 * np.sin(4 * ph); b = bp(R.normal(size=len(t)), 900, 5200) * .32 + bp(R.normal(size=len(t)), 300, 900) * .2; return (y * .5 + b * (.35 + .4 * np.exp(-t * 9))) * a
    y = sum(np.sin(k * ph + k * .7) * g for k, g in enumerate((0, .55, .8, 1., .85, .75, .5, .42, .3, .22, .16, .12, .08))); y = np.tanh(y * .55); y = y * .5 + bp(y, 950, 1900) * 1.1 + bp(y, 2700, 4200) * .5; return y * a * .55
def def_vur(tur, g=1.):
    """Def/bendir: düm, tek, ke"""
    t = ts(.55)
    if tur == 'd': y = np.sin(2 * np.pi * (82 * t + 26 * (1 - np.exp(-t * 26)) / 26 * 3)) * np.exp(-t * 8.5) + .35 * np.sin(2 * np.pi * 171 * t) * np.exp(-t * 17) + .16 * lp(R.normal(size=len(t)), 900) * np.exp(-t * 60)
    else: y = bp(R.normal(size=len(t)), 1700, 7600) * np.exp(-t * (52 if tur == 't' else 75)) * .9 + np.sin(2 * np.pi * 410 * t) * np.exp(-t * 34) * .45
    z = sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((6230, 7410, 8190, 9350, 10480))) * np.exp(-t * 15) * (.030 + .02 * R.random()) * (1 + .6 * np.sin(2 * np.pi * 31 * t)); return (y + z) * g
def davul(g=1., f=48): t = ts(.42); return (np.sin(2 * np.pi * (f * t + 5.4 * (1 - np.exp(-t * 32)))) * np.exp(-t * 8) + .4 * np.exp(-t * 420) * R.normal(size=len(t))) * g
def alkis(g=1.): t = ts(.22); e = sum(np.exp(-np.maximum(t - d, 0) * (190 if d < .02 else 26)) * (t >= d) for d in (0, .009, .019, .029)); return bp(R.normal(size=len(t)), 900, 4200) * e * .5 * g
def zil(d=.05, g=1.): t = ts(d * 5); return hp(R.normal(size=len(t)), 7600) * np.exp(-t / d) * .4 * g
def testere(n, d, kes=2400, det=.09, a=.006, r=.05, dz=9.):
    t = ts(d); y = 0
    for q in (-1, 0, 1): ph = (mz(n + q * det) * t + R.random()) % 1; y = y + 2 * ph - 1
    k = zarf(t, .004, d * .5, .25, r); b = lp(y, kes, 2) * k + lp(y, kes * .35, 2) * (1 - k); return b / 3 * zarf(t, a, dz, .7, r)
def pad(N_, d, kes=1500, a=.35, r=.5): t = ts(d); y = sum(np.sin(2 * np.pi * mz(n + q) * t + R.random() * 6) + .4 * np.sin(4 * np.pi * mz(n + q) * t + R.random() * 6) for n in N_ for q in (-.07, .06)); return lp(y, kes) / len(N_) / 2.6 * np.clip(t / a, 0, 1) * np.clip((d - t) / r, 0, 1)
def pizz(n, d=.42): return lp(tel(n, d, .85, .32, .32), 3400) * 1.0
def cam(n, d=1.6): t = ts(d); f = mz(n); return sum(np.sin(2 * np.pi * f * k * t + k) * np.exp(-t * r) * g for k, r, g in ((1, 3.0, 1), (2.76, 5.5, .5), (5.4, 9, .28), (8.93, 14, .15))) * zarf(t, .001, 9, 1.) * .6
def bip(n, d=.10): t = ts(d); return np.sign(np.sin(2 * np.pi * mz(n) * t)) * .35 * zarf(t, .002, d, .6, .015)
# ---- ses: hapşırık (biçimleyici süzgeçli gırtlak kaynağı + soluk)
def bicim(x, F, B, G_):
    """Zamanla değişen biçimleyiciler: 5 ms'lik parçalar"""
    y = np.zeros(len(x)); H = 256
    for i in range(3):
        z = np.zeros(2); f = np.asarray(F[i]); o = np.zeros(len(x))
        for j in range(0, len(x), H): fr = f[min(j, len(f) - 1)]; r = np.exp(-np.pi * B[i] / SR); a = [1, -2 * r * np.cos(2 * np.pi * fr / SR), r * r]; o[j:j + H], z = lfilter([(1 - r) * 2.2], a, x[j:j + H], zi=z)
        y += o * G_[i]
    return y
def girtlak(f, soluk): ph = np.cumsum(f) / SR; k = ph % 1; y = np.where(k < .6, .5 - .5 * np.cos(np.pi * k / .6 * 1.0), np.exp(-(k - .6) * 16) * 1.) ; y = np.diff(y, prepend=y[0]) * 26; return y * (1 - soluk) + R.normal(size=len(f)) * soluk * .55
def ses_ha(d, f0, f1, boy=1.32, g=1., nefes=.62):
    """İç çekiş: 'ha'"""
    t = ts(d); u = t / d; f = f0 + (f1 - f0) * u ** .7; f = f * (1 + .02 * np.sin(2 * np.pi * 17 * t) * u); x = girtlak(f, nefes); y = bicim(x, [np.full(len(t), v * boy) for v in (820, 1380, 2900)], (110, 130, 220), (1., .75, .5)); return y * np.clip(t / .05, 0, 1) * (.35 + .65 * u) * np.clip((d - t) / .03, 0, 1) * g
def ses_psu(boy=1.32, f0=560, g=1., uz=1.):
    """'pşşu': patlama + ş + kapanan u"""
    a = ts(.028 * uz); p = lp(R.normal(size=len(a)), 2600) * np.exp(-a * 90) * 1.5; b = ts(.17 * uz); s = (bp(R.normal(size=len(b)), 2300 * (boy / 1.32) ** .5, 7200) * 1.5 + bp(R.normal(size=len(b)), 1500, 2600) * .5) * np.minimum(b / .008, 1) * np.exp(-b * 6.5 / uz); c = ts(.30 * uz); u = c / c[-1]; f = f0 * np.exp(-1.05 * u); x = girtlak(f, .16 + .4 * u); v = bicim(x, [np.linspace(640, 350, len(c)) * boy, np.linspace(1350, 820, len(c)) * boy, np.full(len(c), 2500 * boy)], (90, 110, 200), (1., .8, .3)) * np.exp(-c * 5.5 / uz) * np.minimum(c / .012, 1) * 1.15; y = np.zeros(len(a) + len(b) + len(c)); y[:len(a)] += p; i = int(.014 * SR); y[i:i + len(b)] += s; i = int(.055 * uz * SR); y[i:i + len(c)] += v; return np.tanh(y * 1.2) * g
def ses_heb(d, f0, f1, boy=1.32, g=1.): """'hap' başı: a + dudak kapanışı"""; t = ts(d); u = t / d; x = girtlak(f0 + (f1 - f0) * u, .30); return bicim(x, [np.linspace(900, 560, len(t)) * boy, np.linspace(1400, 1000, len(t)) * boy, np.full(len(t), 2900 * boy)], (90, 110, 210), (1., .8, .4)) * np.minimum(t / .012, 1) * np.clip((d - t) / .012, 0, 1) * g
def vin(d, f0, f1, g=1., tepe=.5, gen=.6):
    """Süzgeci kayan hışırtı"""
    t = ts(d); u = t / d; x = R.normal(size=len(t)); o = np.zeros(len(t)); H = 480; z = np.zeros((1, 2))
    for j in range(0, len(t), H): f = f0 * (f1 / f0) ** u[j]; a = max(40, f * (1 - gen * .5)); b = min(20000, f * (1 + gen)); c = butter(1, [a / (SR / 2), b / (SR / 2)], 'band', output='sos'); o[j:j + H], z = sosfilt(c, x[j:j + H], zi=z)
    e = np.where(u < tepe, (u / tepe) ** 2, ((1 - u) / (1 - tepe)) ** 1.5); return o * e * g
def pat(g=1.): t = ts(.9); return (np.sin(2 * np.pi * (38 * t + 9 * (1 - np.exp(-t * 14)))) * np.exp(-t * 4.6) + lp(R.normal(size=len(t)), 500) * np.exp(-t * 11) * .5) * g
def boing(f0=180, f1=420, d=.45, g=1.): t = ts(d); f = f0 + (f1 - f0) * np.exp(-t * 7) + 55 * np.sin(2 * np.pi * 13 * t) * np.exp(-t * 5); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + .3 * np.sin(2 * ph) + .12 * np.sin(3 * ph)) * np.exp(-t * 6.5) * np.minimum(t / .004, 1) * g
def pit(f=900, g=1., d=.07, kay=1.8): t = ts(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + (kay - 1) * t / d)) / SR) * np.exp(-t * 48) * np.minimum(t / .001, 1) * g
def tahta(f=880, g=1.): t = ts(.09); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t * 68) * g + bp(R.normal(size=len(t)), 1800, 5200) * np.exp(-t * 210) * .4 * g
def damla(f=700, g=1.): t = ts(.16); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * (t / .16) ** 1.6)) / SR) * np.exp(-t * 26) * np.minimum(t / .002, 1) * g
def civi(d, f, g=1.): t = ts(d); return np.sin(2 * np.pi * np.cumsum(f + 600 * np.sin(2 * np.pi * 31 * t) * np.exp(-t * 6) + 900 * t / d) / SR) * np.sin(np.pi * t / d) ** 1.5 * g

# ================= beste
M, E, V_ = Hat(), Hat(), Hat(); yk = {k: Hat() for k in ('oda', 'salon', 'kuyu')}
EZGI = [(0, 0), (1, 2), (1.5, 4), (2, 5), (3, 4), (4, 1), (5, 3), (5.5, 4), (6, 2), (7, 0)]     # (vuruş, basamak)
DIZI = dict(maj=[0, 2, 4, 5, 7, 9, 11], hicaz=[0, 1, 4, 5, 7, 8, 10], min=[0, 2, 3, 5, 7, 8, 10], lid=[0, 2, 4, 6, 7, 9, 11]); nt = lambda b, kok, d: kok + DIZI[d][b % 7] + 12 * (b // 7)
def ev_giris():
    t0 = 0.; [M.koy(pad(c, 2.6, 1100, .6, .9), t, .16) for t, c in ((0, (50, 57, 62, 66)), (2, (47, 54, 62, 66)))]
    for i, (v, b) in enumerate([(0, 0), (.75, 2), (1.5, 4), (2., 7), (3., 9)]): yk['salon'].koy(kalimba(nt(b, 74, 'lid'), 2.), v * BT, .26 - .016 * i, -.3 + .15 * i)
    for i in range(4): v = 4 + i; M.koy(pizz((50, 57, 54, 57)[i]), v * BT, .36, -.15)
    for v, n in ((4.5, 74), (5.5, 73), (6.5, 76), (7, 78), (7.5, 81)): yk['oda'].koy(pizz(n - 12), v * BT, .28, .25)
def yun():
    for br in range(2):
        c = ((55, 59, 62, 67), (52, 59, 64, 67), (60, 64, 67, 72), (57, 62, 66, 69))[br * 2:br * 2 + 2]
        for h in range(2):
            t = 4 + br * 2 + h; M.koy(pizz(c[h][0] - 12, .6), t, .42); M.koy(pizz(c[h][0] - 5, .5), t + .5, .30)
            for j, s in enumerate((.0, .25, .375, .5, .75, .875)): [yk['oda'].koy(tel(n + 12, .7, .75, .30), t + s + q * .008, .085 * (1 if j in (0, 3) else .7), .3) for q, n in enumerate(c[h][1:])]
    for v, b in EZGI: yk['oda'].koy(lp(tel(nt(b, 79, 'maj'), .9, .6, .42), 5200), 4 + v * BT, .26, -.22); yk['oda'].koy(kalimba(nt(b, 79, 'maj'), .9), 4 + v * BT, .07, -.1)
    for i in range(8): i % 2 == 1 and M.koy(alkis(.18), 4 + i * BT, 1, .1); M.koy(davul(.30, 52), 4 + i * BT, 1) if i % 2 == 0 else None; [M.koy(zil(.022, .10), 4 + i * BT + q, 1, .35) for q in (.0, .25)]
def karagoz():
    for br in range(4):
        t = 8 + br
        for s, k, g in ((0, 'd', .85), (.25, 't', .40), (.375, 'k', .26), (.5, 't', .55), (.625, 'k', .24), (.75, 'd', .60), (.875, 't', .40)): yk['oda'].koy(def_vur(k, g * .75), t + s, 1, -.12)
        yk['oda'].koy(tel(38, 1.0, .6, .6), t, .30, .2); yk['oda'].koy(tel(45, .5, .6, .6), t + .5, .22, .2)
    P = [(0, .5), (1, .25), (2, .25), (4, .5), (3, .25), (2, .25), (1, .25), (2, .25), (3, .5), (1, .25), (0, .25)]; yk['oda'].koy(nefesli([(nt(b, 74, 'hicaz'), d) for b, d in P], 'zurna'), 8.5, .24, .12)
    [yk['oda'].koy(tel(nt(b, 62, 'hicaz'), .35, .5, .75), 8.5 + s, .16, -.35) for s, b in ((0, 0), (.25, 0), (.5, 1), (.75, 2), (1, 4), (1.25, 4), (1.5, 3), (1.75, 2), (2, 1), (2.25, 2), (2.5, 3), (2.75, 1), (3, 0), (3.125, 1), (3.25, 2), (3.375, 1))]
def ebru():
    for t, c in ((12, (45, 52, 57, 60, 64)), (14, (41, 48, 57, 60, 65)), (15, (40, 52, 56, 59, 64))): yk['kuyu'].koy(pad(c, 2.4 if t < 14 else 1.5, 1500, .3, .7), t, .22)
    P = [(0, .75), (2, .25), (4, .5), (5, .75), (4, .25), (2, .5), (3, .25), (1, .25), (0, .5)]; yk['kuyu'].koy(nefesli([(nt(b, 69, 'min'), d) for b, d in P], 'ney', .009), 13.0 - .5 + .02, .34, -.08)
    ar = [57, 60, 64, 69, 72, 76, 81, 76, 72, 69, 64, 60]; [yk['kuyu'].koy(tel((ar if i < 16 else [n - (4 if n % 12 in (9, 4) else 0) for n in ar])[i % 12] + 0, 1.1, .35, .85, .12), 13.25 + i * .125, .10 + .03 * (i % 4 == 0), .5 * np.sin(i * .6)) for i in range(20)]
    [yk['kuyu'].koy(tel(n, 1.2, .3, .9, .1), 12.02 + i * .045, .09, -.6 + i * .05) for i, n in enumerate((57, 59, 60, 62, 64, 65, 68, 69, 71, 72, 74, 76, 77, 80, 81, 83, 84, 88))]
    [yk['oda'].koy(def_vur('d', .5), t) for t in (13.36, 14, 14.75, 15, 15.5)]; [yk['oda'].koy(def_vur('t', .22), t, 1, .2) for t in (13.75, 14.25, 14.5, 15.25)]
def neon():
    B = [38, 38, 50, 38, 41, 41, 53, 41, 36, 36, 48, 36, 43, 43, 45, 46]
    for i in range(29): t = 16 + i * .125 + .125; (t < 19.7) and M.koy(testere(B[int((t - 16) / .25) % 16] + (12 if i % 2 == 0 else 0) * 0, .14, 900 + 500 * (i % 4 == 0), .05), t, .40)
    for i in range(1, 8): M.koy(davul(.75), 16 + i * BT, 1); i % 2 == 1 and yk['oda'].koy(alkis(.42), 16 + i * BT, 1); [M.koy(zil(.03, .16), 16 + i * BT + q, 1, .3) for q in (.25, .375)]
    for v, b in EZGI: v > 0 and yk['salon'].koy(testere(nt(b, 74, 'min'), .30, 3800, .12), 16 + v * BT, .17, .15)
    [yk['salon'].koy(pad(c, 1.1, 2200, .05, .3), t, .12) for t, c in ((16.25, (50, 57, 62, 65)), (17, (53, 57, 60, 65)), (18, (48, 55, 60, 64)), (19, (43, 50, 58, 62)))]
def halka():
    for i in range(12): t = 20.25 + i * .25; g = .35 + .4 * i / 12; M.koy(davul(g), t) if i % 2 == 1 or i > 7 else None; yk['oda'].koy(def_vur('t' if i % 2 else 'd', g * .5), t, 1, .15)
    for i in range(16): yk['oda'].koy(def_vur('k', .12 + .03 * i), 22 + i * .0625, 1, -.3 + .04 * i)
    [yk['oda'].koy(boing(mz(n) / 2, mz(n), .22, .22), 20.25 + i * .25, 1, -.2) for i, n in enumerate((62, 66, 69))]; [yk['salon'].koy(cam(n), 21.125 + i * .125, .13, .3) for i, n in enumerate((81, 85, 88))]; [yk['oda'].koy(bip(n), 21.56 + i * .09, .16, -.3) for i, n in enumerate((74, 78, 81, 86, 90))]; [yk['oda'].koy(tel(n, .5, .7, .4), 22.1 + i * .1, .20, .2) for i, n in enumerate((67, 71, 74, 79))]
    t = ts(2.0); yk['salon'].koy(sum(np.sin(2 * np.pi * np.cumsum(mz(n) * (1 + .5 * (t / 2) ** 2)) / SR) for n in (50, 57, 62)) * (t / 2) ** 1.6 * .10, 21.0)
def ev_son():
    [yk['salon'].koy(pad(c, d, 1000, .8, 1.), t, .13) for t, d, c in ((23.4, 2.4, (50, 57, 62, 66)), (26.3, 2.8, (43, 50, 59, 62, 66)))]
    for v, b in ((24.0, 0), (24.375, 2), (24.75, 4), (26.5, 4), (26.75, 5), (27.0, 7), (27.375, 4), (27.75, 2), (28.0, 9), (28.25, 7)): yk['salon'].koy(kalimba(nt(b, 74, 'lid'), 2.), v, .22, .2 * np.sin(v * 5))
    for v, n in ((26.5, 43), (27.0, 50), (27.5, 47), (28.0, 50), (28.5, 57)): M.koy(pizz(n), v, .26, -.15)
    t = ts(.86); yk['oda'].koy(sum(np.sin(2 * np.pi * mz(n) * (1 + .012 * t) * t) for n in (69, 70, 76)) * (.5 + .5 * np.sin(2 * np.pi * (11 + 5 * t) * t)) * (t / .86) ** 1.3 * .055, 25.33)   # tutma gerilimi
# ================= efektler
def hap(T, n1, n2, renk, g=1.):
    """Bir hapşırığın sesi: ha.. ha.. pşu. renk: evrene göre işleme"""
    y = np.zeros(int(2.6 * SR)); o = f2(T) - 1.6; k = lambda x, t: y.__setitem__(slice(int((t - o) * SR), int((t - o) * SR) + len(x)), y[int((t - o) * SR):int((t - o) * SR) + len(x)] + x); d1 = min(.24, f2(n2 - n1) * .7); k(ses_ha(d1, 330, 420, g=.55), f2(n1)); d2 = max(.12, f2(T - n2) - .16); k(ses_ha(d2, 400, 560, g=.85), f2(n2)); k(ses_heb(.10, 620, 560, g=.9), f2(T) - .125); k(ses_psu(g=1.15), f2(T) - .004)
    if renk == 'yun': y = lp(y, 3000, 1) * 1.15
    if renk == 'karagoz': y = np.tanh(bp(y, 420, 3900) * 3.) * .55 + y * .25
    if renk == 'ebru': y = y * .7 + np.interp(np.arange(len(y)) - 240 - 150 * np.sin(np.arange(len(y)) / SR * 2 * np.pi * 4.), np.arange(len(y)), y) * .55
    if renk == 'neon': q = 6; z = np.repeat(y[::q], q)[:len(y)]; y = np.round(z * 14) / 14 * .8 + y * .3; y *= 1 + .25 * np.sign(np.sin(np.arange(len(y)) / SR * 2 * np.pi * 100))
    if renk == 'teknik': q = 10; y = np.round(np.repeat(y[::q], q)[:len(y)] * 8) / 8
    V_.koy(y, o, .62 * g); i = o
    (yk['kuyu'] if renk in ('ebru', 'vitray') else yk['oda']).koy(y, o, .16 * g)
def patlama(T, g=1.): t = f2(T); E.koy(pat(.75 * g), t); yk['salon'].koy(vin(.85, 5200, 320, .48 * g, .06), t); E.koy(vin(.34, 380, 3600, .34 * g, .96), t - .34)
def efekt():
    for T, a, b, r, g in ((120, 90, 105, '', 1.), (240, 212, 227, 'yun', 1.), (360, 334, 347, 'karagoz', 1.), (480, 466, 473, 'ebru', 1.), (600, 570, 585, 'neon', 1.), (630, 616, 623, 'yun', .8), (645, 636, 640, 'vitray', .7), (660, 651, 655, 'teknik', .7), (690, 668, 677, '', 1.15)): hap(T, a, b, r, g); patlama(T, g if T < 690 else 1.25)
    O = Z['olay']; k = lambda x, t, g=1., p=0., y='oda': yk[y].koy(x, f2(t), g, p)
    E.koy(lp(R.normal(size=int(3.6 * SR)), 700) * .012 * np.clip(ts(3.6) / .5, 0, 1), 0); [k(civi(.09, 3300 + 500 * np.sin(i * 2.3), .030), t, 1, -.6 + .3 * i, 'salon') for i, t in enumerate((10, 14, 17, 30, 706, 711, 730, 735, 800))]
    k(kalimba(93, 1.), O['konma'], .30); k(damla(1300, .10), O['konma']); k(boing(330, 380, .22, .12), 58); k(kalimba(86, .5), O['sasi'], .10); k(kalimba(87, .5), O['sasi'] + 4, .10)
    for i in range(26): k(tahta(1500 + 900 * R.random(), .075), 120.5 + i * .62, 1, R.uniform(-.8, .8))                                     # ilmek ilmek
    for i in range(9): k(tahta(620 + 45 * i, .10), 174 + i * 1.45, 1, .35)
    k(civi(.42, 520, .06), 174, 1, .35); k(boing(150, 520, .6, .42), O['sokul'], 1, .3); k(vin(.5, 900, 260, .10, .3), 198, 1, .1)
    k(vin(.35, 2600, 300, .30, .2), 241); k(vin(.4, 200, 900, .22, .7), 246); k(tahta(300, .3), 250)
    for t, f in ((268, 700), (283, 760), (290, 520), (304, 560), (312, 980), (319, 1040), (326, 1100)): k(tahta(f, .34), t, 1, .25 if t > 265 else 0)
    k(vin(.16, 900, 2600, .22, .5), 286.5); k(vin(.16, 2600, 900, .22, .5), 300.5); k(pit(620, .30, .08, .6), O['gaga'])
    for t in (291, 305):                                                                                                                          # seyirci kıkırtısı
        for i in range(16): k(ses_ha(.075, 620 + 260 * R.random(), 520, 1.55, .10, .35), t + R.random() * 13, 1, R.uniform(-.9, .9))
    [k(ses_ha(.35, 420 + 60 * i, 620 + 50 * i, 1.5, .10, .5), 331 + i * .7, 1, -.7 + .35 * i) for i in range(5)]
    for i in range(34): k(damla(420 + 900 * R.random(), .16), 361 + i * .78, 1, R.uniform(-.8, .8), 'kuyu')
    k(vin(.55, 260, 2400, .42, .35), 386, 1, 0, 'salon'); k(pat(.4), 389); [k(damla(300 + 500 * R.random(), .20), 391 + i * .9, 1, R.uniform(-.7, .7), 'salon') for i in range(12)]; k(damla(260, .30), 401)
    for i, t in enumerate((403, 412, 421, 430)): k(vin(.42, 1500, 700 + 200 * i, .20, .45, .4), t, 1, (-.5, .5)[i % 2], 'salon')
    t = ts(.86); E.koy(bp(R.normal(size=len(t)), 500, 1800) * np.sin(np.pi * t / .86) * (.5 + .5 * np.sin(2 * np.pi * (3 + 8 * t) * t)) * .26, f2(437)); k(damla(1500, .34), O['damla'], 1, 0, 'kuyu')
    # neon: vızıltı, yanma, harfler, kısa devre
    t = ts(4.05); v = np.sign(np.sin(2 * np.pi * 100 * t)) * .5 + np.sin(2 * np.pi * 200 * t) * .5; v = bp(v, 180, 2600) * .035 * np.clip((t - .2) / .1, 0, 1) * (1 + .3 * (R.random(len(t) // 2400 + 1).repeat(2400)[:len(t)] - .5)); E.koy(v * np.clip((4.02 - t) / .02, 0, 1), 16)
    zap = lambda g, d=.06: bp(np.sign(np.sin(2 * np.pi * 120 * ts(d))) * .6 + R.normal(size=int(d * SR)), 1100, 8200) * np.exp(-ts(d) * 34) * g
    [k(zap(.34), t, 1, R.uniform(-.4, .4)) for t in (486, 487.5, 489, 491)]; [k(zap(.16), t, 1, 0) for t in range(495, 556, 15)]
    for i, t in enumerate((540, 548, 555, 562)): k(bip(81 + 3 * i, .07), t, .30, .7 - .2 * i); k(zap(.16), t, 1, .6 - .2 * i)
    for i, t in enumerate((570, 577, 585, 592, 596, 599)): k(zap(.36, .09), t, 1, -.6 + .24 * i); k(bip(62 + (0, 3, 7, 10, 12, 15)[i], .12), t, .34, -.6 + .24 * i)
    for i in range(22): k(cam(88 + R.integers(0, 22), .5), 600.5 + R.random() ** 1.6 * 14, .10, R.uniform(-.9, .9), 'salon')
    [k(zap(.5, .08), t, 1, R.uniform(-.6, .6)) for t in (600, 601.5, 603, 605, 608)]
    k(vin(.3, 300, 900, .3, .3), 603); k(tahta(180, .4), 606); [k(tahta(200 + 60 * R.random(), .18), 604 + i * 2, 1, R.uniform(-.5, .5)) for i in range(5)]
    for i in range(20): k(cam(91 + R.integers(0, 17), .4), 631 + i * .8, .065, R.uniform(-.9, .9), 'salon')
    for i in range(14): k(bip(86 + (i * 5) % 12, .03), 646 + i * .9, .09, R.uniform(-.6, .6))
    for i in range(18): k(tahta(1500 + 900 * R.random(), .07), 661 + i * .8, 1, R.uniform(-.8, .8))
    k(boing(500, 700, .5, .08), 702); V_.koy(ses_ha(.5, 420, 300, 1.32, .30, .75), f2(723)); k(kalimba(93, 1.), O['son_konma'], .30); k(damla(1300, .08), O['son_konma'])
    V_.koy(ses_ha(.18, 330, 400, g=.5), f2(748)); V_.koy(ses_ha(.24, 400, 590, g=.75), f2(754)); k(pit(300, .3, .06, .7), O['tut']); [V_.koy(ses_heb(.07, 520 + 14 * i, 500, 1.2, .13), f2(766 + i * 2.6)) for i in range(7)]; V_.koy(ses_ha(.62, 520, 250, 1.3, .55, .70), f2(O['oh'])); k(vin(.6, 1500, 400, .10, .2), O['oh'])
    k(pit(1200, .22, .05, 1.5), O['al'] + 2); k(kalimba(86, .8), O['al'] + 3, .16)
    kum = lambda g, d=.13: (bp(R.normal(size=int(d * SR)), 500, 3800) * (R.random(int(d * SR)) > .72) * 1.6 + lp(R.normal(size=int(d * SR)), 420) * .7) * np.exp(-ts(d)[:int(d * SR)] * 22) * g
    k(kum(.5, .22), 819)
    for t in (822, 826, 830): k(kum(.42), t, 1, .25); k(tahta(150, .22), t, 1, .25)
    k(kum(.5, .16), O['filizlen'], 1, .3); k(pit(420, .45, .09, 2.2), O['filizlen'], 1, .3); k(kum(.4, .2), O['govde'], 1, .3); k(boing(260, 620, .4, .30), O['govde'], 1, .3); k(pit(900, .40, .06, 1.9), O['biyik'], 1, .3); k(kalimba(98, 1.2), O['biyik'], .26, .3)
    V_.koy(ses_ha(.11, 800, 900, 1.95, .36, .5), f2(859), 1, .25); V_.koy(ses_ha(.15, 900, 1180, 1.95, .5, .5), f2(863), 1, .25); V_.koy(ses_heb(.06, 1250, 1100, 1.95, .5), f2(868), 1, .25); V_.koy(ses_psu(1.95, 1150, .75, .72), f2(870), 1, .22); yk['salon'].koy(ses_psu(1.95, 1150, .3, .72), f2(870), 1, .22)
    patlama(870, 1.25); [k(kalimba(86 + 2 * i, .5), 871 + i, .10, .3) for i in range(6)]
    for i, (t, g) in enumerate(((870, 1), (876, .8), (882, .8), (888, 1.))): E.koy(davul(.8 * g), f2(t)); yk['oda'].koy(alkis(.4 * g), f2(t)); yk['salon'].koy(pad((62 + 2 * i, 66 + 2 * i, 69 + 2 * i, 74 + 2 * i), .3, 3200, .01, .2), f2(t), .26)
    [k(cam(91 + R.integers(0, 17), .4), 876.5 + i * .5, .08, R.uniform(-.9, .9), 'salon') for i in range(12)]; [k(bip(86 + (i * 5) % 12, .03), 882 + i * .5, .12, R.uniform(-.6, .6)) for i in range(12)]; k(vin(.4, 6000, 900, .3, .1), 888, 1, 0, 'salon'); yk['salon'].koy(kalimba(74, 1.) + kalimba(81, 1.) * .7, f2(892), .20)
if __name__ == '__main__':
    ev_giris(); yun(); karagoz(); ebru(); neon(); halka(); ev_son(); efekt(); t = np.arange(len(M.b)) / SR
    duk = np.ones(len(t))                                        # hapşırıkta müzik geri çekilir
    for T in (120, 240, 360, 480, 600, 630, 645, 660, 690, 870): u = t - f2(T) + .16; g = .75 if T in (120, 240, 360, 480, 600, 690, 870) else .45; duk = np.minimum(duk, np.where((u > 0) & (u < .16), 1 - g * u / .16, np.where(u >= .16, 1 - g * np.exp(-np.maximum(u - .20, 0) * 5.5), 1)))
    muz = M.b + yanki(yk['oda'].b, .7, .32) + yanki(yk['salon'].b, 1.7, .42, .02) + yanki(yk['kuyu'].b, 2.8, .55, .03, 6500); x = muz * duk[:, None] + E.b + yanki(V_.b, .5, .14); x = x[:N]; x = np.stack([hp(x[:, i], 28) for i in (0, 1)], 1); x *= .30 / np.sqrt(np.mean(x ** 2)) * .475
    # yumuşak sınırlayıcı
    p = np.abs(x).max(1); w = int(.004 * SR); from_ = np.lib.stride_tricks.sliding_window_view(np.pad(p, (w, w), 'edge'), 2 * w + 1).max(1); g = np.minimum(1, .86 / np.maximum(from_, 1e-6)); a = np.exp(-1 / (SR * .06)); g = np.minimum(g, lfilter([1 - a], [1, -a], g[::-1], zi=[g[-1] * a])[0][::-1]); g = np.minimum(g, lfilter([1 - a], [1, -a], g, zi=[g[0] * a])[0]); x = x * g[:, None]; x = np.clip(x, -.89, .89); e = np.ones(N); q = int(.012 * SR); e[-q:] = np.linspace(1, 0, q); x *= e[:, None]
    with wave.open(KOK + '/cache/ses.wav', 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767 + np.random.default_rng(0).uniform(-.5, .5, x.shape)).astype('<i2').tobytes())
    print('tepe', abs(x).max(), 'rms', np.sqrt((x ** 2).mean()), 'en cok kisma', g.min())
