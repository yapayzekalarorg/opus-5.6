"""Tum ses numpy ile sentez: 120 BPM, Re minor -> final Re major. audio.py cikti.wav"""
import numpy as np, sys, wave
from scipy.signal import fftconvolve, butter, sosfilt, sosfiltfilt
SR = 48000; DUR = 30.0; NS = int(SR * (DUR + 4)); r = np.random.default_rng(7); dry = np.zeros((NS, 2)); wet = np.zeros((NS, 2))
def T(d): return np.arange(int(SR * d)) / SR
def midi(n): return 440. * 2 ** ((n - 69) / 12)
def put(x, t, g=1., pan=0., rev=.25):
    if x.ndim == 1: a = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2
    i = int(t * SR); s = 0
    if i < 0: s = -i; i = 0
    x = x[s:]; n = min(len(x), NS - i)
    if n > 0: dry[i:i + n] += x[:n] * g * (1 - rev * .5); wet[i:i + n] += x[:n] * g * rev
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x, axis=0)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'highpass', fs=SR, output='sos'), x, axis=0)
def env(n, a, d, p=1.): t = np.arange(n) / SR; e = np.minimum(t / max(a, 1e-4), 1) * np.minimum((n / SR - t) / max(d, 1e-4), 1); return np.clip(e, 0, 1) ** p
def noise(d): return r.normal(0, 1, int(SR * d))
def saw(f, d, ph=0): t = T(d); p = (f * t + ph) % 1; return 2 * p - 1
def pad(notes, t0, d, g=.1, cut=1400, a=.5, rel=1.0, rev=.5, bright=0):
    n = int(SR * (d + rel)); o = np.zeros((n, 2))
    for m in notes:
        for k in range(5):
            f = midi(m) * 2 ** (r.normal(0, 5) / 1200); x = saw(f, (d + rel), r.random())[:n]; p = r.uniform(-.8, .8); o[:, 0] += x * (1 - p) / 2; o[:, 1] += x * (1 + p) / 2
    o = lp(o, cut, 2); e = np.minimum(T(d + rel)[:n] / a, 1) * np.clip((d + rel - T(d + rel)[:n]) / rel, 0, 1); put(o * e[:, None] ** 1.3, t0, .58 * g / len(notes) ** .6, rev=rev * .6)
def bell(m, d=2., k=3.5, idx=2.2): t = T(d); f = midi(m); return np.sin(2*np.pi*f*t + idx * np.exp(-t * 4) * np.sin(2*np.pi*f*k*t)) * np.exp(-t * 3 / d * 1.4) * np.minimum(t / .003, 1)
def box(m, d=1.4): t = T(d); f = midi(m); return sum(a * np.sin(2*np.pi*f*q*t) * np.exp(-t * dc) for q, a, dc in ((1, 1, 3.2), (3.0, .32, 7), (5.4, .16, 13), (9.1, .07, 22))) * np.minimum(t / .002, 1)
def marimba(m, d=.7): t = T(d); f = midi(m); return (np.sin(2*np.pi*f*t) * np.exp(-t * 7) + .35 * np.sin(2*np.pi*f*3.93*t) * np.exp(-t * 22) + .12 * np.sin(2*np.pi*f*9.2*t) * np.exp(-t * 45)) * np.minimum(t / .002, 1)
def ks(m, d=2.2, bright=.5, damp=.4965, bend=0.):
    f = midi(m); N = int(SR / f); b = r.uniform(-1, 1, N); b = b * bright + np.convolve(b, np.ones(6) / 6, 'same') * (1 - bright); n = int(SR * d); o = np.zeros(n); buf = b.copy(); i = 0
    while i < n: k = min(N, n - i); o[i:i + k] = buf[:k]; buf = damp * (buf + np.roll(buf, -1)); i += N
    if bend: t = T(d); ix = np.clip(np.cumsum(1 + bend * np.exp(-((t - .16) / .07) ** 2)), 0, n - 1); o = np.interp(ix, np.arange(n), o)
    return o * np.minimum(T(d) / .001, 1) * np.clip((d - T(d)) / .2, 0, 1)
def sq(m, d, duty=.5): t = T(d); p = (midi(m) * t) % 1; return np.where(p < duty, 1., -1.) * env(len(t), .002, .03)
def piano(m, d=3.): t = T(d); f = midi(m); return sum((.62 ** k) * np.sin(2*np.pi*f*(k + 1)*np.sqrt(1 + 4e-4*(k + 1)**2)*t + k) * np.exp(-t * (1.1 + .55 * k) * (f / 330) ** .4) for k in range(9)) * np.minimum(t / .003, 1) * np.clip((d - t) / .3, 0, 1)
def kick(d=.5, f0=120, f1=42): t = T(d); return np.sin(2*np.pi*(f1*t + (f0 - f1) / 26 * (1 - np.exp(-26*t)))) * np.exp(-t * 7) * np.minimum(t / .002, 1)
def boom(d=2.6): t = T(d); return np.sin(2*np.pi*(34*t + 52 / 9 * (1 - np.exp(-9*t)))) * np.exp(-t * 1.9) + lp(noise(d), 300) * np.exp(-t * 9) * .5
def whoosh(d=.95, up=True):
    n = int(SR * d); x = r.normal(0, 1, (n, 2)); t = np.linspace(0, 1, n); o = np.zeros((n, 2)); B = 14
    for k in range(B): c = 220 * 2 ** (k * .42); w = np.exp(-((np.log2(c / 220) - (.3 + 5.2 * t ** 1.6)) / .95) ** 2); o += bp(x, c * .85, min(c * 1.18, SR * .45), 1) * w[:, None]
    e = t ** 2.6 * np.clip((1 - t) / .03, 0, 1); s = np.sin(2*np.pi*np.cumsum(90 * 2 ** (t * 3.2)) / SR) * e * .35; return o * e[:, None] + s[:, None]
def tail(d=1.3): n = int(SR * d); t = np.linspace(0, 1, n); return hp(r.normal(0, 1, (n, 2)), 1500) * (np.exp(-t * 6) * np.minimum(t / .004, 1))[:, None]
def hiss(d=.24): n = int(SR * d); t = np.linspace(0, 1, n); return bp(noise(d), 3800, 9500) * np.sin(np.pi * t) ** 1.5 * (.55 + .45 * np.sin(2*np.pi*26*t*d) ** 2)
# ---- gecisler (dalis tam vurusta biter)
for c in (4, 8, 12, 16, 20, 24, 26): put(whoosh(), c - .95, .20, rev=.3); put(boom(), c, .42 if c != 24 else .30, rev=.15); put(tail(), c, .055, rev=.6)
# ---- 0-4 ev: orman, nabiz, tema ipucu (piyano)
def forest(t0, t1, g=1., fi=.4, fo=.6):
    d = t1 - t0; n = int(SR * d); t = np.arange(n) / SR; w = lp(r.normal(0, 1, (n, 2)), 520, 1) * (.6 + .4 * np.sin(2*np.pi*.23*t + 1))[:, None] + hp(lp(r.normal(0, 1, (n, 2)), 6500, 1), 2500) * .10; put(w * env(n, fi, fo)[:, None], t0, .045 * g, rev=.2)
    for _ in range(int(d * 2.2)):                                      # kuslar
        q = t0 + r.uniform(0, d - .5); f = r.uniform(2600, 4600); pn = r.uniform(-.9, .9)
        for k in range(r.integers(2, 6)): u = T(.075); put(np.sin(2*np.pi*(f*u + r.uniform(-9000, 9000) * u * u)) * np.sin(np.pi*u/.075) ** 2, q + k * r.uniform(.085, .13), .016 * g, pn, .7)
def cricket(t0, t1): 
    for q in np.arange(t0, t1, .52): u = T(.16); put(np.sin(2*np.pi*4300*u) * (np.sin(2*np.pi*31*u) > 0) * np.sin(np.pi*u/.16), q, .006, .6, .4)
forest(0, 4.4, 1., .02); cricket(.1, 4); pad([38, 50, 57, 62, 65], 0, 3.9, .20, 900, .02, .8); 
for q, m in ((0, 74), (.5, 77), (1., 81), (1.5, 76), (2., 74), (2.75, 69), (3., 72), (3.5, 77)): put(piano(m), q, .085, .15 * np.sin(q * 3), .55)
for q in np.arange(0, 4, .5): put(kick(.45, 75, 38), q, .24 if q % 1 == 0 else .13, 0, .1)
for q in (.55, 1.15, 1.75): put(hiss(.32), q, .085, .3, .25)
# ---- 4-8 kozmos: genis koro pedi, alt oktav, parlayan canlar
pad([34, 46, 53, 58, 62, 65, 69], 4, 3.7, .34, 2300, .25, .9, .7); pad([70, 74, 77, 81], 4.2, 3.5, .10, 5200, 1.2, .8, .9)
u = T(4.); put(np.sin(2*np.pi*29.1*u) * env(len(u), .1, .6), 4, .30, 0, 0)
for k, m in enumerate((86, 81, 77, 88, 84, 81, 89, 93)): put(bell(m, 2.4, 3.5, 1.6), 4 + k * .5, .040, .8 * (-1) ** k, .85)
for q, m in ((4, 74), (5, 77), (6, 81), (7, 76)): put(piano(m - 12, 3), q, .10, 0, .6)
for q in np.arange(4, 8, .5): put(kick(.5, 95, 36), q, .34 if q % 1 == 0 else .16, 0, .15)
for q in (5.35, 6.0): put(hiss(.35), q, .05, .4, .7)
# ---- 8-12 piksel: chiptune; sekizlik adimlar ve yem sesi goruntuyle ayni karede
ar = [53, 57, 60, 65, 69, 65, 60, 57, 55, 60, 64, 67, 72, 67, 64, 60]; mel = [77, 0, 81, 0, 84, 81, 77, 76, 74, 76, 77, 0, 79, 0, 72, 0]
for k in range(16): put(lp(sq(ar[k] + 12, .115, .25), 7000), 8 + k * .25, .040, -.5, .10); put(lp(sq(ar[(k + 2) % 16] + 12, .115, .25), 7000), 8.125 + k * .25, .030, .5, .10)
for k, m in enumerate(mel):
    if m: put(lp(sq(m, .21, .5), 8000), 8 + k * .25, .050, .1, .15)
for k in range(8): b = (41, 41, 41, 41, 48, 48, 43, 43)[k]; t = T(.42); p = (midi(b - 0) * t) % 1; put(np.round((4 * np.abs(p - .5) - 1) * 8) / 8 * env(len(t), .003, .06), 8 + k * .5, .16, 0, .05)
for k in range(16): put(hp(np.repeat(r.normal(0, 1, 700), 3), 3000) * np.exp(-np.arange(2100) / 420), 8 + k * .25, .035 if k % 2 else .015, .2, .05)
for k in range(8): put(kick(.22, 210, 55), 8 + k * .5, .30, 0, .05); 
for q in (9.65, 10.9):
    for i, m in enumerate((88, 95)): put(sq(m, .07 if i == 0 else .34, .5) * np.exp(-T(.07 if i == 0 else .34) * 6), q + i * .07, .075, .2, .2)
    put(hp(np.repeat(r.normal(0, 1, 3000), 4), 900) * np.exp(-np.arange(12000) / 2200), q, .06, .1, .1)
# ---- 12-16 murekkep: koto (Karplus-Strong), bambu flut, taiko; firca suruntusu
pad([43, 50, 55, 62], 12, 3.7, .13, 700, .4, .9, .8)
for q, m, b in ((12, 67, 0), (12.25, 70, 0), (12.5, 74, .012), (13.25, 72, 0), (13.5, 74, 0), (13.75, 79, .015), (14.5, 77, 0), (14.75, 74, 0), (15, 72, .012), (15.375, 70, 0), (15.625, 67, 0)): put(ks(m, 2.4, .75, .4982, b), q, .20, .35 * np.sin(q * 5), .5)
for q, m in ((12, 43), (14, 38)): put(ks(m, 3.2, .4, .4992), q, .26, -.2, .5)
def flute(m, d, g0=0): t = T(d); vb = 1 + .006 * np.sin(2*np.pi*5.2*t) * np.clip(t / .5, 0, 1); f = midi(m) * vb * (1 - .05 * np.exp(-t * 14)); ph = 2*np.pi*np.cumsum(f) / SR; e = env(len(t), .09, .25); return (np.sin(ph) + .22 * np.sin(2*ph) + .10 * np.sin(3*ph)) * e + bp(noise(d), 1500, 5000)[:len(t)] * e * .10
for q, m, d in ((12.5, 86, 1.0), (13.5, 84, .5), (14, 82, .5), (14.5, 79, 1.4)): put(flute(m - 12, d), q, .055, .25, .75)
for q, g in ((12, .5), (13.5, .26), (14, .42), (15, .24), (15.25, .24), (15.5, .32), (15.75, .36)): put(kick(.8, 130, 52) + bp(noise(.8), 180, 700) * np.exp(-T(.8) * 26) * .5, q, g, -.15, .4)
for q, d in ((12.05, .7), (13.0, .4), (14.2, .5)): put(bp(noise(d), 900, 3600) * env(int(SR*d), .12, .3) * (.7 + .3 * np.sin(2*np.pi*17*T(d))), q, .035, -.3, .3)
# ---- 16-20 derin deniz: bogulmus ped, balina, baloncuk, FM canlar
pad([38, 45, 50, 53, 57], 16, 3.8, .40, 420, .3, .9, .6); pad([62, 65, 69, 72, 76], 16.2, 3.6, .13, 2200, 1., .9, .95)
for q, a, b, d in ((16.6, 57, 64, 1.3), (18.3, 62, 53, 1.4)): t = T(d); x = t / d; f = midi(a) * 2 ** ((b - a) / 12 * (x + .25 * np.sin(np.pi * x * 2))); ph = 2*np.pi*np.cumsum(f) / SR; put((np.sin(ph) + .4 * np.sin(2*ph + .6 * np.sin(ph * .5))) * np.sin(np.pi * x) ** 1.2, q, .10, .5, .95)
for k, m in enumerate((74, 81, 77, 84, 76, 81, 74, 88)): put(bell(m, 2.6, 2.0, 1.2), 16 + k * .5, .055, .7 * (-1) ** k, .9)
for _ in range(34): f = r.uniform(380, 1300); t = T(.07); put(np.sin(2*np.pi*(f*t + f * 5 * t * t)) * np.sin(np.pi*t/.07) ** 2, r.uniform(16, 19.8), r.uniform(.012, .035), r.uniform(-.9, .9), .5)
for q in np.arange(16, 20, 1.): put(lp(kick(.7, 80, 34), 160), q, .50, 0, .2); put(lp(kick(.5, 70, 34), 140), q + .25, .24, 0, .2)
# ---- 20-24 imkansiz: Shepard gami (hic bitmeyen yukselis) + marimba + muzik kutusu
t = T(4.1); o = np.zeros(len(t))
for k in range(9): pos = (k + t / 4 * 1.0) % 9; f = 27.5 * 2 ** pos; a = np.exp(-((pos - 4.3) / 1.55) ** 2); o += np.sin(2*np.pi*np.cumsum(f) / SR + k) * a
put(o * env(len(t), .05, .15), 20, .060, 0, .4); pad([46, 53, 58, 62], 20, 1.95, .20, 1300, .05, .3); pad([48, 55, 60, 64], 22, 1.95, .20, 1500, .05, .3)
sc = [70, 72, 74, 77, 79, 82]; 
for k in range(32): m = sc[k % 6] + 12 * ((k // 6) % 2) - 12 + (2 if k >= 16 else 0); put(marimba(m), 20 + k * .125, .13 if k % 4 == 0 else .085, .6 * np.sin(k * .8), .3)
for q, m in ((20, 86), (20.75, 89), (21.5, 93), (22, 88), (22.75, 91), (23.5, 96)): put(box(m, 1.8), q, .070, .3, .7)
for k in range(8): put(kick(.4, 110, 45), 20 + k * .5, .30, 0, .1); put(hp(noise(.06), 6000) * np.exp(-T(.06) * 70), 20.25 + k * .5, .030, .3, .15)
# ---- 24-26 kurgu: her malzemenin kendi vurusu; davullar sikisir
hits = [24, 24.5, 25, 25 + 8/30, 25.5, 25 + 23/30]
x = np.zeros(int(SR*.42)); 
for _ in range(90): i = r.integers(0, len(x) - 400); x[i:i+300] += r.normal(0, 1, 300) * np.exp(-np.arange(300) / 50) * r.random() ** 2
put(hp(x, 1200), 24, .16, 0, .15)                                                       # kagit
for f in (1870, 2960, 4410, 6230): t = T(1.6); put(np.sin(2*np.pi*f*t) * np.exp(-t * 4), 24.5, .040, (f / 4000 - 1) * .6, .7)   # cam
put(lp(kick(.5, 100, 50), 260) + lp(noise(.5), 500) * np.exp(-T(.5) * 22), 25, .42, 0, .15)   # yun
for f in (1240, 3310, 5020): t = T(.7); put(np.sin(2*np.pi*f*t) * np.exp(-t * 14), hits[3], .075, .2, .4)     # porselen
t = T(.36); put(lp(saw(110, .36) * 1. + np.sign(np.sin(2*np.pi*(1400*t*np.exp(-t*9)))) * .6, 5200) * np.exp(-t * 7), 25.5, .15, 0, .3)   # neon
put(lp(sum(saw(midi(m), .5) for m in (57, 61, 64, 69, 73)), 4200) * np.exp(-T(.5) * 5), hits[5], .070, 0, .35)  # cizgi roman: nefesli vurus
for h in hits: put(kick(.35, 180, 48), h, .52, 0, .1); put(bp(noise(.22), 900, 7000) * np.exp(-T(.22) * 20), h, .10, 0, .25)
for k in range(16): put(bp(noise(.09), 1200, 8000) * np.exp(-T(.09) * 45), 24 + k * .125, .018 + .075 * (k / 15) ** 2, 0, .2)
pad([45, 52, 57, 61, 64], 24, 1.9, .24, 2600, .02, .15); t = T(2.); put(np.sin(2*np.pi*55*t) * env(len(t), .01, .1), 24, .22, 0, 0)
# ---- 26-30 final: tema tam olarak, Re major; sonunda ilk karenin sesine cozulur
forest(25.9, 30.0, 1., .5, .02); pad([38, 50, 57, 62, 66, 69], 26, 3.2, .36, 2400, .03, 1.2, .6); pad([74, 78, 81, 85, 88], 26, 2.6, .11, 5200, .6, 1.4, .9)
for q, m in ((26, 74), (26.5, 78), (27, 81), (27.5, 88), (28, 86), (28.5, 81), (29, 78), (29.5, 74)): put(piano(m, 3.), q, .125, .2 * np.sin(q * 3), .55); put(bell(m + 12, 2.2, 3.5, .9), q, .024, -.4, .85)
for q, m in ((26, 50), (27, 57), (28, 54), (29, 50)): put(piano(m, 3.), q, .13, -.2, .4)
for q in np.arange(26, 30, .5): put(kick(.45, 85, 38), q, (.36 if q % 1 == 0 else .18) * (1 if q < 28.5 else .75), 0, .1)
for q in (28.15, 28.75): put(hiss(.34), q, .085, .3, .25)
# ---- yanki + ana cikis
n = int(SR * 2.8); t = np.arange(n) / SR; ir = r.normal(0, 1, (n, 2)) * np.exp(-t * 2.5)[:, None]; ir = lp(ir, 5200, 1); ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); W = np.stack([fftconvolve(wet[:, c], ir[:, c])[:NS] for c in (0, 1)], 1)
x = dry + W * .70; x = hp(x, 24)
SEC = [(0, 4, -17.5), (4, 8, -15), (8, 12, -15.5), (12, 16, -16), (16, 20, -15.5), (20, 24, -15.5), (24, 26, -14), (26, 30, -14)]; gt, gv = [], []     # bolum dengesi: yumusak kazanc egrisi
for a, b, tg in SEC: rms = 20 * np.log10(np.sqrt((x[int((a + .5) * SR):int((b - .9) * SR)] ** 2).mean())); gt += [a + .06, b - .06]; gv += [tg - rms] * 2
x = x * (10 ** (np.interp(np.arange(NS) / SR, gt, gv) / 20))[:, None]
x[:int(4 * SR)][:, :] += x[int(DUR * SR):int(DUR * SR) + int(4 * SR)] * .6            # sonun yankisi basa sarkar: dongu dikissiz
x = x[:int(DUR * SR)]; x = np.tanh(x * 1.25)
x = x / np.abs(x).max() * .89; w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close(); print('ses', len(x) / SR, 'sn')
