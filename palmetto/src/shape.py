"""Palmetto misir yilaninin olculeri (saf numpy). Birim: 10 cm. 1.2 m boy, ~3 cm cap."""
import numpy as np
L, R, HL, HW = 12.0, 0.155, 0.37, 0.108
QV = 0.745           # sirt pullarinin bittigi, karin plakalarinin basladigi yer
EYE_H, EYE_Q, EYE_R = 0.395, 0.345, 0.0242
NOS_H, NOS_Q = 0.082, 0.335

def ss(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def pchip(xk, yk, x):
    xk, yk = np.asarray(xk, float), np.asarray(yk, float); x = np.clip(x, xk[0], xk[-1])
    h = np.diff(xk); d = np.diff(yk) / h; m = np.zeros_like(yk)
    w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    ok = d[:-1] * d[1:] > 0
    m[1:-1][ok] = (w1 + w2)[ok] / (w1[ok] / d[:-1][ok] + w2[ok] / d[1:][ok])
    m[0], m[-1] = d[0], d[-1]
    i = np.clip(np.searchsorted(xk, x) - 1, 0, len(h) - 1); t = (x - xk[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * yk[i] + t * (1 - t) ** 2 * h[i] * m[i]
            + t * t * (3 - 2 * t) * yk[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])

_h  = [0, .012, .035, .07, .12, .2, .3, .38, .46, .56, .68, .8, .9, 1.0, 1.12, 1.3, 1.7]
_W  = [0, .185, .315, .405, .465, .53, .605, .665, .715, .80, .92, .99, 1.0, .965, .89, .815, .79]
_Zt = [0, .15, .26, .355, .445, .545, .65, .715, .75, .77, .78, .785, .785, .785, .785, .78, .77]
_Zb = [0, .10, .19, .26, .32, .385, .445, .485, .515, .545, .575, .60, .61, .62, .63, .635, .62]

def body_r(s):
    return R * pchip([0, .04, .10, .2, .35, .5, .65, .78, .84, .9, .955, .985, 1.0, 1.01],
                     [.54, .55, .68, .86, .98, 1.0, .95, .80, .68, .47, .25, .12, .03, .0], np.asarray(s) / L)

def profile(s):
    s = np.asarray(s, float); h = np.clip(s / HL, 0, 1.7); q = np.sqrt(h); k = np.sqrt(np.array(_h))
    r = body_r(s); b = ss(1.05, 1.65, s / HL)
    W  = pchip(k, _W, q) * HW * (1 - b) + r * b
    Zt = pchip(k, _Zt, q) * HW * (1 - b) + .97 * r * b
    Zb = pchip(k, _Zb, q) * HW * (1 - b) + .78 * r * b
    nt = 2.45 * (1 - b) + 2.05 * b; nb = 2.5 * (1 - b) + 2.55 * b
    return W, Zt, Zb, nt, nb

# (s, q) -> kesit noktasi tablosu; q: 0 sirt orta cizgisi, 1 karin orta cizgisi, yay boyu esit
_S = np.concatenate([1.8 * HL * np.linspace(0, 1, 260) ** 2, np.linspace(1.8 * HL, L, 260)[1:]])
_NQ = 161
def _table():
    W, Zt, Zb, nt, nb = profile(_S); ph = np.linspace(0, np.pi, 720)
    top = np.cos(ph) >= 0; n = np.where(top[None], nt[:, None], nb[:, None])
    y = W[:, None] * np.abs(np.sin(ph))[None] ** (2 / n)
    z = np.where(top[None], Zt[:, None], -Zb[:, None]) * np.abs(np.cos(ph))[None] ** (2 / n)
    d = np.hypot(np.diff(y, axis=1), np.diff(z, axis=1)); c = np.concatenate([np.zeros((len(_S), 1)), np.cumsum(d, 1)], 1)
    P = c[:, -1]; Ty = np.zeros((len(_S), _NQ)); Tz = np.zeros_like(Ty); g = np.linspace(0, 1, _NQ)
    for i in range(len(_S)):
        if P[i] < 1e-9: continue
        Ty[i] = np.interp(g * P[i], c[i], y[i]); Tz[i] = np.interp(g * P[i], c[i], z[i])
    return Ty, Tz, P
_Ty, _Tz, _P = _table()

def perim(s): return np.interp(s, _S, _P)          # yarim cevre
def zbot(s): return np.interp(s, _S, profile(_S)[2])

def surf(s, q):
    s = np.asarray(s, float); q = np.asarray(q, float)
    fi = np.interp(s, _S, np.arange(len(_S))); i = np.minimum(fi.astype(int), len(_S) - 2); u = fi - i
    qa = np.abs(q); qa = np.where(qa > 1, 2 - qa, qa); sg = np.sign(q) * np.where(np.abs(q) > 1, -1, 1)
    fj = qa * (_NQ - 1); j = np.minimum(fj.astype(int), _NQ - 2); v = fj - j
    def bl(T): return ((T[i, j] * (1 - v) + T[i, j + 1] * v) * (1 - u) + (T[i + 1, j] * (1 - v) + T[i + 1, j + 1] * v) * u)
    return np.stack([s, sg * bl(_Ty), bl(_Tz)], -1)

def normal(s, q):
    es = np.maximum(1e-4, .004 * np.minimum(np.asarray(s, float) + .01, 1)); eq = .006
    lo = np.maximum(s - es, 0)
    a = surf(s + es, q) - surf(lo, q); b = surf(s, q + eq) - surf(s, q - eq)
    n = np.cross(a, b); ln = np.linalg.norm(n, axis=-1, keepdims=True); n = n / np.maximum(ln, 1e-12)
    p = surf(s, q); ref = p * [0, 1, 1] + np.array([-1e-3, 0, 0])
    n *= np.sign((n * ref).sum(-1, keepdims=True) + 1e-15)
    tip = np.asarray(s) < 2e-4
    n[tip] = [-1, 0, 0]
    return n
