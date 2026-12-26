"""Palmetto: her pul ayri geometri. Dinlenme pozunda (s, y, z) kurulur, sonra bir egri boyunca tasinir."""
import bpy, numpy as np, os
from shape import *
from nodes import material, G, V
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cache')
S0, S1, NS = -0.75, L * 1.0, 1700      # egri cercevesi izgarasi
SG = np.linspace(S0, S1, NS)

def spacing(s, a0=.069): return a0 * np.clip(body_r(np.maximum(s, .5)) / R, .10, 1) ** .75

def rows():
    s, out = .55 * HL, []
    while s < L * .994: out.append(s); s += spacing(s)
    return np.array(out)

def flecks(nk, nj, seed=5, dens=.034):
    """0 yok, 1 turuncu, 2 gri-kahve + turuncu uc, 3 koyu kahve. Tek pul ya da 2-3 pulluk kume."""
    r = np.random.default_rng(seed); F = np.zeros((nk, nj), int); mid = (nj - 1) / 2
    for k in range(nk):
        for j in range(nj):
            lat = abs(j - mid) / mid
            if r.random() < dens * (1.15 - .75 * lat ** 2):
                t = r.choice([1, 2, 3], p=[.50, .32, .18]); F[k, j] = t
                for _ in range(r.choice([0, 1, 2], p=[.52, .33, .15])):
                    dk, dj = [(0, 1), (0, -1), (1, 0), (-1, 1)][r.integers(4)]
                    if 0 <= k + dk < nk and 0 <= j + dj < nj: F[k + dk, j + dj] = t if r.random() < .6 else 1
    return F

def patches(lod):
    """Kiremit gibi binen pullar. Donus: rest (N,3), quads, suv (x,v,tur), rnd, fleck"""
    nu, nv = {2: (11, 9), 1: (8, 7), 0: (6, 5)}[lod]
    K = rows(); J = 27; mid = 13; dq = 2 * QV / J; F = flecks(len(K), J)
    kk, jj = np.meshgrid(np.arange(len(K)), np.arange(J), indexing='ij'); kk, jj = kk.ravel(), jj.ravel()
    a = spacing(K[kk]); s0 = K[kk] + a * .5 * (jj % 2); q0 = (jj - mid) * dq
    qa = np.abs(q0); start = HL * np.interp(qa, [0, .10, .22, .32, .5, .62, .75], [.775, .79, .70, .765, .775, .80, .78])
    ok = (s0 > start) & (s0 < L * .992); s0, q0, a, kk, jj = s0[ok], q0[ok], a[ok], kk[ok], jj[ok]
    r = np.random.default_rng(3); n = len(s0); rnd = r.random((n, 3)); fl = F[kk, jj].astype(float)
    x = np.linspace(-.64, .70, nu); v = np.linspace(-1, 1, nv)
    xn = np.where(x < 0, -x / .64, x / .70); w = (1 - xn ** 1.45) ** .80; w[0] = .14; w[-1] = .10
    X, VV = np.meshgrid(x, v, indexing='ij'); Wd = w[:, None] * VV
    X = X - .055 * VV ** 2 * (X > 0)                                   # arka uc yuvarlak
    s = s0[:, None, None] + X[None] * a[:, None, None]
    q = q0[:, None, None] + Wd[None] * dq * 1.13
    edge = np.maximum(np.abs(VV), 0); rim = ss(.80, 1.0, edge); rim[-1] = 1
    keel = np.exp(-(Wd / .13) ** 2) * ss(-.5, 0, X) * (1 - ss(.4, .68, X))
    lat = np.abs(q0) / QV
    hh = (-.040 + .092 * (X + .64) / 1.34 - .040 * Wd ** 2)[None] - .026 * rim[None] + (.015 * (1 - lat) ** 1)[:, None, None] * keel[None]
    hh = hh * a[:, None, None] * (1 + .10 * (rnd[:, 2] - .5))[:, None, None]
    s = np.minimum(s, L * .999); p = surf(s, q) + normal(s, q) * hh[..., None]
    P = p.reshape(-1, 3); i = np.arange(nu * nv).reshape(nu, nv)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    Fq = (f[None] + (np.arange(n) * nu * nv)[:, None, None]).reshape(-1, 4)
    suv = np.stack(np.broadcast_arrays(X[None], Wd[None], np.zeros((n, 1, 1))), -1).reshape(-1, 3)
    rep = lambda A: np.repeat(A, nu * nv, 0)
    fv = np.stack([fl, rnd[:, 0] * 0 + kk, jj], 1).astype(float)
    info = dict(s0=s0, q0=q0, a=a, fl=fl, nu=nu, nv=nv, dq=dq)
    # karin plakalari
    kv = K[K > .84 * HL]; av = spacing(kv); m = len(kv); nx, nb = (7, 25) if lod else (5, 17)
    x = np.linspace(-.25, 1.12, nx); b = np.linspace(-1, 1, nb); X, B = np.meshgrid(x, b, indexing='ij')
    X = X - .30 * np.abs(B) ** 6; half = (1 - QV) + dq * .35
    s = np.clip(kv[:, None, None] + X[None] * av[:, None, None], 0, L * .999); psi = B[None] * half
    q = np.broadcast_to(np.where(psi >= 0, 1 - psi, -(1 + psi)), s.shape)
    hh = (-.05 + .10 * (X + .25) / 1.37 - .05 * ss(.9, 1, np.abs(B)))[None] * av[:, None, None]
    p2 = surf(s, q) + normal(s, q) * hh[..., None]; i = np.arange(nx * nb).reshape(nx, nb)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    F2 = (f[None] + (np.arange(m) * nx * nb)[:, None, None]).reshape(-1, 4) + len(P)
    suv2 = np.stack(np.broadcast_arrays(X[None], B[None], np.ones((m, 1, 1))), -1).reshape(-1, 3)
    rnd2 = np.repeat(r.random((m, 3)), nx * nb, 0); fv2 = np.zeros((m * nx * nb, 3))
    return (np.vstack([P, p2.reshape(-1, 3)]), np.vstack([Fq, F2]), np.vstack([suv, suv2]),
            np.vstack([rep(rnd), rnd2]), np.vstack([rep(fv), fv2]), info)

def tube(s, nq):
    q = np.linspace(-1, 1, nq, endpoint=False); S, Q = np.meshgrid(s, q, indexing='ij')
    n = len(s); i = np.arange(n * nq).reshape(n, nq); j = np.roll(i, -1, 1)
    return S, Q, np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)

def bil(T, hm, S, qa):
    fi = np.clip(S / HL / hm, 0, 1) * (T.shape[0] - 1.001); fj = np.clip(qa, 0, 1) * (T.shape[1] - 1.001)
    i, j = fi.astype(int), fj.astype(int); u, v = fi - i, fj - j
    return (T[i, j] * (1-u) * (1-v) + T[i+1, j] * u * (1-v) + T[i, j+1] * (1-u) * v + T[i+1, j+1] * u * v)

def head(lod):
    d = np.load(os.path.join(CACHE, 'headmap.npz')); hm = float(d['HM'])
    nh, nq = {2: (430, 640), 1: (300, 440), 0: (150, 220)}[lod]
    S, Q, F = tube(np.concatenate([[0], HL * .99 * np.linspace(.012, 1, nh) ** 1.55]), nq)
    P = surf(S, Q); N = normal(S, Q); qa = np.abs(Q)
    D, DM = bil(d['D'], hm, S, qa), bil(d['DM'], hm, S, qa)
    Da = np.minimum(D, DM); fade = ss(.0, .05, S / HL)
    disp = -.0015 * np.exp(-(D / .0014) ** 2) * fade + .0011 * (1 - np.exp(-Da / .013)) * fade - .0085 * bil(d['REAR'], hm, S, qa)
    disp -= .0050 * np.exp(-(DM / .0021) ** 2)
    ec = surf(np.array([EYE_H * HL]), np.array([EYE_Q]))[0]; en = normal(np.array([EYE_H * HL]), np.array([EYE_Q]))[0]
    ap = P * [1, 0, 1] + np.abs(P * [0, 1, 0]); w = ap - ec; ax = (w * en).sum(-1); rd = np.linalg.norm(w - ax[..., None] * en, axis=-1)
    disp += .0036 * np.exp(-((rd - EYE_R * 1.10) / .0042) ** 2)                     # goz cevresi kabartisi
    disp -= .030 * ss(EYE_R * .99, EYE_R * .80, rd) * (np.abs(w).max(-1) < .06)
    disp += .0035 * np.exp(-((ap - ec - np.array([0, 0, .018])) ** 2).sum(-1) / .022 ** 2)   # kas cikintisi
    nc = surf(np.array([NOS_H * HL]), np.array([NOS_Q]))[0]; dn = np.linalg.norm(ap - nc, axis=-1)
    disp += .0018 * np.exp(-((dn - .0072) / .003) ** 2) - .0075 * np.exp(-(dn / .0042) ** 2)
    P = P + N * disp[..., None]
    huv = np.stack([S / HL / hm, (Q + 1) / 2, D], -1)
    return P.reshape(-1, 3), F, huv.reshape(-1, 3), d['col'], ec, en

def eyes(ec, en, n=48):
    th = np.linspace(0, np.pi, n); ph = np.linspace(0, 2 * np.pi, n * 2, endpoint=False); T, H = np.meshgrid(th, ph, indexing='ij')
    out, uv, F = [], [], []; i = np.arange(n * 2 * n).reshape(n, 2 * n); j = np.roll(i, -1, 1)
    f = np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)
    for sd in (1, -1):
        nrm = en + np.array([-.02, 0, -.17]); nrm /= np.linalg.norm(nrm); e1 = np.cross([0, 0, 1], nrm); e1 /= np.linalg.norm(e1); e2 = np.cross(nrm, e1)
        d = np.cos(T)[..., None] * nrm + np.sin(T)[..., None] * (np.cos(H)[..., None] * e1 + np.sin(H)[..., None] * e2)
        bulge = 1 + .05 * np.exp(-(T / .55) ** 2)
        p = ec - en * EYE_R * .52 + d * EYE_R * 1.06 * bulge[..., None]
        out.append((p * [1, sd, 1]).reshape(-1, 3)); uv.append(np.stack([T, H, T * 0], -1).reshape(-1, 3)); F.append((f if sd == 1 else f[:, ::-1]) + len(F) * len(f0(i)))
    return np.vstack(out), np.vstack(F), np.vstack(uv)
def f0(i): return i.ravel()

class Snake:
    def __init__(s, lod=1, name='Palmetto', mats=None, density=None):
        s.objs = []; s.lod = lod; s.name = name; s.parent = None
        P, F, suv, rnd, fl, s.info = patches(lod)
        s.scales = s._mesh('scales', P, F, dict(suv=suv, srnd=rnd, fleck=fl))
        S, Q, F = tube(np.concatenate([np.linspace(.70 * HL, L * .99, 1500), [L * .9995]]), 40)
        P = surf(S, Q) - normal(S, Q) * (.004 * np.clip(body_r(S) / R, .1, 1))[..., None]
        s.skin = s._mesh('skin', P.reshape(-1, 3), F, {})
        P, F, huv, col, ec, en = head(lod); s.head = s._mesh('head', P, F, dict(huv=huv)); s.headcol = col; s.headD = np.load(os.path.join(CACHE, 'headmap.npz'))
        P, F, uv = eyes(ec, en); s.eyes = s._mesh('eyes', P, F, dict(euv=uv)); s.eye_rest = ec
        s.tongue = s._mesh('tongue', *s._tongue(0, 0), dict())
        s._prep()
    def _mesh(s, nm, P, F, attrs):
        me = bpy.data.meshes.new(s.name + '_' + nm); F = np.asarray(F, np.int32)
        me.vertices.add(len(P)); me.loops.add(F.size); me.polygons.add(len(F))
        me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel()); me.loops.foreach_set('vertex_index', F.ravel())
        me.polygons.foreach_set('loop_start', np.arange(0, F.size, F.shape[1], dtype=np.int32))
        me.update(calc_edges=True); me.shade_smooth()
        for k, v in attrs.items():
            a = me.attributes.new(k, 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(v, np.float32).ravel())
        o = bpy.data.objects.new(s.name + '_' + nm, me); bpy.context.scene.collection.objects.link(o)
        o['rest'] = 0; s.objs.append(o); s.__dict__.setdefault('rest', {})[o.name] = np.asarray(P, np.float64); return o
    def _tongue(s, ext, wave, lift=0.):
        """ext 0..1 disari cikma; catalli dil, iki uc dalgalanir."""
        n, m = 40, 10; ln = .27 * max(ext, .001); P, F = [], []
        z0 = float(surf(np.array([.02 * HL]), np.array([.6]))[0, 2]) - .001; ph = np.linspace(0, 2 * np.pi, m, endpoint=False)
        for sd in (1, -1):
            t = np.linspace(0, 1, n); x = .03 - ln * t * (1 - .12 * abs(wave) * t); fork = ss(.50, 1.0, t) ** 1.0
            y = sd * (.0032 * (1 - .4 * t) + .034 * fork * ext); z = z0 + (wave * .085 * t ** 1.7 + lift * t + .012 * fork * sd * wave) * ext
            w = np.interp(t, [0, .45, .55, .9, 1], [.0042, .0040, .0030, .0014, .0003]); h = np.interp(t, [0, .5, 1], [.0022, .0018, .0003])
            i = np.arange(n * m).reshape(n, m); j = np.roll(i, -1, 1); F.append(np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4) + len(P) * n * m)
            P.append(np.stack([np.broadcast_to(x[:, None], (n, m)), y[:, None] + w[:, None] * np.cos(ph), z[:, None] + h[:, None] * np.sin(ph)], -1).reshape(-1, 3))
        return np.vstack(P), np.vstack(F)
    def set_tongue(s, ext, wave, lift=0.):
        P, _ = s._tongue(ext, wave, lift); s.rest[s.tongue.name] = P; s._prep1(s.tongue.name); s.tongue.hide_render = bool(ext < .02)
    def _prep1(s, k):
        P = s.rest[k]; f = np.clip((P[:, 0] - S0) / (S1 - S0) * (NS - 1), 0, NS - 1.001); i = f.astype(np.int32)
        s.idx[k] = (i, (f - i).astype(np.float32)[:, None], P[:, 1:2].astype(np.float32), P[:, 2:3].astype(np.float32))
    def _prep(s):
        s.idx = {}
        for k in s.rest: s._prep1(k)
    def deform(s, k, fr):
        i, u, y, z = s.idx[k]; C, B, U = fr
        g = lambda A: A[i] * (1 - u) + A[i + 1] * u
        return g(C) + y * g(B) + z * g(U)
    def pose(s, fr, vel=None):
        """fr: (C,B,U) SG uzerinde. vel: (t+dt/4, t-dt/4) cerceveleri -> merkezi farkla hiz (hareket bulanikligi)."""
        fr = [np.asarray(a, np.float32) for a in fr]; vel = vel and [[np.asarray(a, np.float32) for a in v] for v in vel]
        for o in s.objs:
            p = s.deform(o.name, fr); o.data.attributes['position'].data.foreach_set('vector', p.ravel())
            if vel:
                a = o.data.attributes.get('velocity') or o.data.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT')
                a.data.foreach_set('vector', ((s.deform(o.name, vel[0]) - s.deform(o.name, vel[1])) * 2 * VELK).ravel())
            o.data.update()
    def setmat(s, body, skin, headm, eye, tongue):
        for o, m in zip((s.scales, s.skin, s.head, s.eyes, s.tongue), (body, skin, headm, eye, tongue)):
            o.data.materials.clear(); o.data.materials.append(m)
VELK = 30.0

# ---------------- yol ve cerceveler
class Path:
    def __init__(s, pts, ups=None, res=.02):
        p = np.asarray(pts, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        n = int(d[-1] / res) + 2; g = np.linspace(0, d[-1], n); s.len = d[-1]; s.g = g
        s.p = np.stack([np.interp(g, d, p[:, k]) for k in range(3)], 1)
        ups = np.broadcast_to([0, 0, 1.], p.shape) if ups is None else np.asarray(ups, float); s.u = np.stack([np.interp(g, d, ups[:, k]) for k in range(3)], 1)
        s.t0 = unit(s.p[0] - s.p[3]); s.t1 = unit(s.p[-1] - s.p[-4])
    def pos(s, u):
        q = np.stack([np.interp(u, s.g, s.p[:, k]) for k in range(3)], -1)
        return q + np.maximum(u - s.len, 0)[..., None] * s.t1 + np.maximum(-u, 0)[..., None] * s.t0
    def up(s, u): return unit(np.stack([np.interp(u, s.g, s.u[:, k]) for k in range(3)], -1))
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

def spline(P, n=60, closed=False):
    P = np.asarray(P, float); e = np.vstack([P[-1:], P, P[:2]]) if closed else np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = []
    for i in range(1, len(e) - 2):
        a, b, c, d = e[i-1], e[i], e[i+1], e[i+2]
        o.append(((-a+3*b-3*c+d)*t**3 + (3*a-6*b+3*c)*t**2 + (-3*a+3*c)*t + (a+4*b+c)) / 6)   # B-spline: egrilik surekli
    return np.vstack(o)

def rot(v, axis, ang):
    ang = np.asarray(ang)[..., None]; c, s = np.cos(ang), np.sin(ang)
    return v * c + np.cross(axis, v) * s + axis * (axis * v).sum(-1, keepdims=True) * (1 - c)

def frames(path, uh, lift=True, yaw=0., pitch=0., roll=0., stab=.75, wob=None, neck=(1.0, 3.4), size=1.0):
    """Govde basin gectigi yoldan gecer. Bas ucu sertlestirilir ve dengelenir; yaw/pitch boyuna dagitilir."""
    s = SG; C = path.pos(uh - s * size); U = path.up(uh - s * size)
    if wob is not None: C = C + wob(s, C, U)
    T = -np.gradient(C, s, axis=0); T = unit(T)
    a, b = neck[0] * HL, neck[1] * HL; w = 1 - ss(a, b, s); i1 = int(np.searchsorted(s, b)); ia = int(np.searchsorted(s, a)); im = int(np.searchsorted(s, (a + b) / 2))
    hd = unit(T[ia] * (1 - stab) + T[im] * stab)
    T2 = unit(T * (1 - w[:, None]) + hd * w[:, None])
    Bv = unit(np.cross(U, T2)); U2 = unit(np.cross(T2, Bv))
    if np.any(yaw) or np.any(pitch):
        up = np.broadcast_to(U2[im], T2.shape); T2 = rot(T2, up, w * yaw); Bv = unit(np.cross(U, T2)); T2 = rot(T2, -Bv, w * pitch)
        U2 = unit(np.cross(T2, unit(np.cross(U, T2)))); 
    ds = (s[1] - s[0]) * size; C2 = C.copy()
    seg = -(T2[:i1] + T2[1:i1+1]) / 2 * ds
    C2[:i1] = C[i1] - np.cumsum(seg[::-1], 0)[::-1]
    T2 = unit(-np.gradient(C2, s, axis=0)); Bv = unit(np.cross(U2, T2)); U2 = unit(np.cross(T2, Bv))
    if np.any(roll): U2 = rot(U2, T2, w * roll); Bv = unit(np.cross(U2, T2))
    if lift: C2 = C2 + U2 * (zbot(np.clip(s, .25 * HL, L)) * size)[:, None]
    return C2, Bv * size, U2 * size

def at(fr, s, y=0., z=0.):
    """Yilanin (s,y,z) noktasinin dunya konumu."""
    C, B, U = fr; g = lambda A: np.array([np.interp(s, SG, A[:, k]) for k in range(3)])
    return g(C) + y * g(B) + z * g(U)

def scale_frame(fr, s, q):
    """Bir pulun dunya konumu ve disa bakan normali (kamera dalislari icin)."""
    p = surf(np.array([s]), np.array([q]))[0]; n = normal(np.array([s]), np.array([q]))[0]
    a, b = at(fr, p[0], p[1], p[2]), at(fr, p[0] + n[0] * .1, p[1] + n[1] * .1, p[2] + n[2] * .1); return a, unit(b - a)
