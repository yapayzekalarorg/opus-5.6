"""Evren 2: Piksel. LCD yesili klasik 'yilan' oyunu; kupkup Palmetto misir tanesi toplar."""
from shot import *; import mats
from nodes import material, world
A, B_, C_, D_ = (.006, .034, .010), (.022, .105, .026), (.145, .285, .012), (.27, .43, .014)   # 4 tonlu LCD paleti
STEP = .25                                                                        # sekizlik nota: 1 hucre
PATHC = [(-15, 2), (-6, 2), (-6, -1), (-1, -1), (-1, 3), (4, 3), (4, -2), (9, -2), (9, 3), (16, 3)]
N0 = 15
def cells():
    out = []
    for (a, b), (c, d) in zip(PATHC[:-1], PATHC[1:]):
        n = max(abs(c - a), abs(d - b)); out += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
    return np.array(out, float)
CELLS = cells(); H0 = 19                                                          # t=0'da bas hucresi
EAT = [H0 + 6, H0 + 11]                                                            # yem hucreleri
def bevel_tile(b):
    """Bir kup yuzu karosu: kabarik, pahli kare. Donus: 8 kose + 5 yuz (z yukari)."""
    o, i, h = .5, .5 - b, b * .9; V = np.array([(-o, -o, 0), (o, -o, 0), (o, o, 0), (-o, o, 0), (-i, -i, h), (i, -i, h), (i, i, h), (-i, i, h)]); return V, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
FACES = [((1, 0, 0), (0, 1, 0)), ((-1, 0, 0), (0, -1, 0)), ((0, 1, 0), (-1, 0, 0)), ((0, -1, 0), (1, 0, 0)), ((0, 0, 1), (1, 0, 0)), ((0, 0, -1), (1, 0, 0))]
def tiled_cube(name, m, colf, mat, size=.90, b=.16):
    """m x m karoyla kapli kup; colf(yuz,i,j)->renk"""
    V, F, C = [], [], []; bv, bf = bevel_tile(b); h = size / 2; k = size / m
    for f, (n, u) in enumerate(FACES):
        n, u = np.array(n, float), np.array(u, float); v = np.cross(n, u)
        for i in range(m):
            for j in range(m):
                c = n * h + u * ((i + .5) * k - h) + v * ((j + .5) * k - h); o = len(V); V += list(c + (bv[:, :1] * u + bv[:, 1:2] * v + bv[:, 2:] * n) * k); F += [tuple(o + q for q in ff) for ff in bf]; C += [colf(f, i, j)] * 8
    o = mesh(name, V, F, mat); a = o.data.attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.array(C), np.ones(len(C))].astype(np.float32).ravel()); return o
def plastic(name, col=None, rough=.32, coat=.5, em=0.):
    m, g = material(name); c = col or V_attr(g); b = g.principled(Base_Color=c, Roughness=rough, Coat_Weight=coat, Coat_Roughness=.12, Emission_Color=c, Emission_Strength=em); g.out(b); return m
def V_attr(g): return g.attr('col', 'Color')
def voxmesh(name, vox, mat, k=1., b=.10):
    """vox: {(x,y,z):renk} -> gorunen yuzleri pahli kup karolari"""
    V, F, C = [], [], []; bv, bf = bevel_tile(b)
    for (x, y, z), col in vox.items():
        for n, u in FACES:
            if (x + n[0], y + n[1], z + n[2]) in vox: continue
            n, u = np.array(n, float), np.array(u, float); v = np.cross(n, u); c = np.array([x, y, z + .5]) + n * (.5 - b * .9); o = len(V); V += list((c + bv[:, :1] * u + bv[:, 1:2] * v + bv[:, 2:] * n) * k); F += [tuple(o + q for q in ff) for ff in bf]; C += [col] * 8
    o = mesh(name, V, F, mat); a = o.data.attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.array(C), np.ones(len(C))].astype(np.float32).ravel()); return o
DIG = ["111101101101111", "010110010010111", "111001111100111", "111001111001111", "101101111001001", "111100111001111", "111100111101111", "111001001001001", "111101111101111", "111101111001111"]
def ease(x): return ss(0, .62, x)
class Shot_(Shot):
    name = 'voxel'; dive = .85
    def setup(s, res, pct, spp):
        s.sc, s.cam_o = reset(res, pct, spp, view='Khronos PBR Neutral', look=None); r = np.random.default_rng(12); s.r = r
        pl = plastic('snakep', rough=.30); W = (.70, .665, .675); cols = [(.78, .10, .008), (.78, .10, .008), (.40, .045, .012), (.25, .19, .165)]
        s.seg = []; M = 6
        for k in range(N0 + 4):
            fl = {}
            for f in range(6):
                for _ in range(r.integers(1, 4) if f != 5 else 0):
                    i, j = r.integers(0, M, 2); c = cols[r.integers(0, 4)]; fl[f, i, j] = c
                    if r.random() < .5: fl[f, min(i + 1, M - 1), j] = c
            if k == 5: fl[3, 2, 3] = fl[4, 2, 2] = cols[0]
            jit = {}
            s.seg.append(tiled_cube(f'seg{k}', M, (lambda f, i, j, fl=fl: fl.get((f, i, j), tuple(np.array(W) * (.94 + .06 * ((i * 7 + j * 13 + f * 5) % 5) / 4)))), pl, .90 if k else 1.0))
        hd = s.seg[0]; BK = (.012, .006, .008); SV = (.42, .47, .45); bk = plastic('eyeb', BK, .1, 1.); sv = plastic('eyes', SV, .25, .6); tg = plastic('tng', (.55, .03, .035), .3, .6); s.ton = []
        def box(nm, c, d, m, par):
            bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = nm; o.scale = d; o.location = c; o.data.materials.append(m); o.parent = par; bv = o.modifiers.new('b', 'BEVEL'); bv.width = .02; bv.segments = 2; return o
        for sd in (1, -1): box('e1', (.16, sd * .50, .16), (.36, .09, .36), sv, hd); box('e2', (.20, sd * .535, .16), (.18, .09, .18), bk, hd); box('n', (.505, sd * .16, .04), (.03, .09, .09), bk, hd)
        for c, d in (((.72, 0, -.16), (.5, .09, .06)), ((1.0, .09, -.16), (.18, .09, .06)), ((1.0, -.09, -.16), (.18, .09, .06))): s.ton.append(box('t', c, d, tg, hd))
        for o in s.ton: o['x'] = o.location.x
        # zemin: LCD piksel karolari
        fm = plastic('floor', rough=.42, coat=.25); vox = {}
        n = 23
        for x in range(-n, n + 9):
            for y in range(-13, 20):
                e = max(abs(x - 2) - 12.5, abs(y - 1) - 6.5, 0); h = 0 if e <= 0 else int(min(7, (e * .55) * (.6 + 1.1 * vnoise(np.array(x * .23), np.array(y * .23), 3)))); near = y < -5
                if near: h = min(h, 0)
                c = np.array(C_) * (1.0 if (x + y) % 2 else .86) if e <= 0 else np.array([D_, C_, B_][min(2, h // 2)]) * (.9 + .2 * r.random()) * .72
                for z in range(max(0, h - 2), h + 1): vox[x, y, z - 1] = tuple(c if z == h else np.array(B_))
        voxmesh('floor', vox, fm, 1., .05); s.vox = vox
        pn = {(x, 0, z): (tuple(np.array(D_) * (1.08 if (x + z) % 2 else 1.)) if 0 < x < 21 and 0 < z < 10 else B_) for x in range(22) for z in range(11)}; q = voxmesh('panel', pn, plastic('panel', rough=.5, coat=.2, em=.10), .42, .05); q.location = (-2.6, 9.0, 0.)
        # misir tarlasi: koyu tonlu piksel saplar
        cp = plastic('corn', rough=.45, coat=.2); st = []
        for k in range(4):
            v = {}; H = 13 + k
            for z in range(H): v[0, 0, z] = B_
            for z in range(2, H - 1, 2):
                q = (z // 2 + k) % 4; dx, dy = [(1, 0), (0, 1), (-1, 0), (0, -1)][q]
                for i, dz in ((1, 0), (2, 1), (3, 1), (4, 0)): v[dx * i, dy * i, z + dz] = B_ if i < 3 else C_
            for z in (6, 7, 8, 9): v[1, 1, z] = D_
            for z in range(H, H + 3): v[0, 0, z] = D_
            st.append(voxmesh(f'st{k}', v, cp, .20, .08))
        P = []
        for x in range(-22, 31):
            for y in range(10, 18):
                if r.random() < .55 or y == 10: z = max([a[2] for a in [(x, y, z) for z in range(-1, 9)] if a in vox] or [-1]); P.append((x + r.uniform(-.3, .3), y + r.uniform(-.3, .3), z + 1))
        P = np.array(P); scatter('field', P, np.stack([0 * P[:, 0], 0 * P[:, 0], r.integers(0, 4, len(P)) * np.pi / 2], 1), r.uniform(.9, 1.45, len(P)), st)
        # yem: altin misir tanesi / koc
        km = plastic('kern', None, .22, .8, .06); v = {}
        for z in range(11):
            w = [2, 3, 3, 3, 3, 3, 3, 2, 2, 1, 0][z]
            for x in range(-3, 4):
                for y in range(-3, 4):
                    if x * x + y * y <= w * w + .5: v[x, y, z + 2] = (.86, .36, .004) if (x + y + z) % 2 else (.95, .52, .012)
        for q in range(4):
            dx, dy = [(1, 0), (0, 1), (-1, 0), (0, -1)][q]
            for z in range(7):
                rr = [2, 3, 4, 4, 4, 5, 6][z]
                for e in range(-(2 if z < 4 else 1 if z < 6 else 0), (2 if z < 4 else 1 if z < 6 else 0) + 1): v[dx * rr + dy * e, dy * rr + dx * e, z] = (.05, .26, .02) if (z + e) % 2 else (.07, .33, .03)
        for x in (-1, 0, 1):
            for y in (-1, 0, 1): v[x, y, 0] = v[x, y, 1] = (.05, .26, .02)
        s.food = [voxmesh(f'food{i}', dict(v), km, .092, .10) for i in range(2)]
        s.bits = []; 
        for i in range(2):
            for k in range(26):
                bpy.ops.mesh.primitive_cube_add(size=.13); o = bpy.context.object; o.data.materials.append(plastic('bit', [(.9, .55, .03), (.80, .765, .77), (.78, .10, .008)][k % 3], .3, .5, .2) if k < 3 and i == 0 else s.bits[k % 3][0].data.materials[0]); d = r.normal(0, 1, 3); d[2] = abs(d[2]) + 1.2; s.bits.append((o, i, d * r.uniform(1.2, 2.6), r.uniform(-9, 9, 3)))
        # skor tabelasi: 000 -> gercek voksel rakamlar
        s.dg = {}; dm = plastic('dig', (.004, .024, .008), .30, .5)
        for p in range(3):
            for q in ({0}, {4}, {6, 7, 8})[p]:
                v = {(c, 0, 4 - rw): A for rw in range(5) for c in range(3) if DIG[q][rw * 3 + c] == '1'}; o = voxmesh(f'dg{p}{q}', v, dm, .60, .08); o.location = (-1.15 + p * 2.25, 8.5, .82); s.dg[p, q] = o
        w, g = world(s.sc); g.out(g.node('ShaderNodeBackground', {'Color': g.mix((.30, .46, .05), (.55, .72, .20), g.coord('Generated').xyz()[2].ss(-.05, .5)), 'Strength': .40}), kind='ShaderNodeOutputWorld')
        light('SUN', (-7.5, -4, 6.8), (0, 0, 0), 5.0, .03, (1, .94, .84)); light('AREA', (12, 6, 9), (2, 1, 0), 900, 5, (.9, 1, .7)); s.portal_out = 5; s.size = 1.; s.cam_o.data.dof.use_dof = True
    # hucre yolu uzerinde adim adim ama yumusak ilerleme
    def u(s, t): k = np.floor(t / STEP); return H0 + k + float(ease(t / STEP - k)) - 1
    def p(s, u): i = np.clip(int(np.floor(u)), 0, len(CELLS) - 2); f = u - i; return CELLS[i] * (1 - f) + CELLS[i + 1] * f
    def hz(s, t, k):
        z = .5
        for e in EAT:                                                             # yutulan tane govdeden gecen bir tumsek olur
            dt = t - ((e - H0 + 1) * STEP - .06); z += 0
        return z
    def seg_m(s, t, k):
        u = s.u(t) - k; p = s.p(u); d = s.p(u + .12) - s.p(u - .12); a = np.arctan2(d[1], d[0]); sc = 1.
        for e in EAT:
            te = (e - H0 + 1) * STEP - .10
            if t > te: w = (t - te) / .07 - k; sc += .20 * np.exp(-(w / 1.1) ** 2)
        if k >= N0: sc *= float(ss(0, .2, t - (((EAT[(k - N0) // 2]) - H0 + 1) * STEP))) + 1e-3
        fr_ = t / STEP - np.floor(t / STEP); hop = .10 * np.sin(np.pi * min(fr_ / .62, 1)) * (k == 0)
        return p, a, sc, .5 + hop + (.45 * (sc - 1)) + (k % 3) * .009
    def apply(s, t):
        for f, key_ in ((s.sc.frame_current - 1, 0), (s.sc.frame_current, 1), (s.sc.frame_current + 1, 2)):
            tt = (f - s.f0) / FPS
            def K(o, *ps):
                for p in ps: o.keyframe_insert(p, frame=f)
            for k, o in enumerate(s.seg): p, a, sc, z = s.seg_m(tt, k); a = a if k == 0 else 0.; a0 = o.get('a', a); a = a0 + (a - a0 + np.pi) % (2 * np.pi) - np.pi; o['a'] = float(a); o.location = (*p, z); o.rotation_euler = (0, 0, a); o.scale = (sc,) * 3; K(o, 'location', 'rotation_euler', 'scale')
            ex = max(0., np.sin(tt * 2 * np.pi / (4 * STEP) * 1.0)) ** .5 if (tt / STEP) % 4 < 2 else 0.
            for o in s.ton: o.location.x = .50 + (o['x'] - .50) * max(ex, .02) - .06; K(o, 'location')
            for i, o in enumerate(s.food):
                te = (EAT[i] - H0 + 1) * STEP - .10; t0 = -9 if i == 0 else (EAT[0] - H0 + 1) * STEP; g_ = float(ss(0, .25, tt - t0)) * (1 + .25 * np.sin(min(max(tt - t0, 0) / .4, 1) * np.pi)) * float(tt < te); c = CELLS[EAT[i]]; o.location = (*c, .10 + .08 * np.sin(tt * 5)); o.rotation_euler = (0, .18, tt * 2.6); o.scale = (max(g_, 1e-3),) * 3; K(o, 'location', 'rotation_euler', 'scale')
            for o, i, v, w in s.bits:
                dt = tt - ((EAT[i] - H0 + 1) * STEP - .10); c = CELLS[EAT[i]]; on = 0 < dt < .9; h = .6 + v[2] * dt - 4.6 * dt * dt if on else -3; h = max(h, .065) if on else h; o.location = (c[0] + v[0] * max(dt, 0), c[1] + v[1] * max(dt, 0), h); o.rotation_euler = w * max(dt, 0); q = (1 - ss(.55, .9, dt)) if on else 1e-3; o.scale = (float(q) + 1e-3,) * 3; K(o, 'location', 'rotation_euler', 'scale')
        n = sum(t > (e - H0 + 1) * STEP - .1 for e in EAT)
        for (p, q), o in s.dg.items(): o.hide_render = not (q == (0, 4, 6 + n)[p]); 
    def pose(s, t, blur=True): pass
    def cam(s, t):
        h = np.append(s.p(H0 - 1 + key(t, [(-1, -4), (4.4, 17.6)]) - 1.2), .4); a = key(t, [(-1, -.95), (0, -.72), (4, -.05)]); d = key(t, [(-1, 10), (0, 17.5), (2.4, 15.5), (4, 12)]); el = key(t, [(-1, .30), (0, .34), (2.6, .40), (4, .55)])
        T = h * np.array([.62, .45, 1]) + np.array([.9, 1.0, key(t, [(0, 1.0), (2.6, .7), (4, .3)])]) + np.array([0, 0, key(t, [(0, 0), (1.4, .75), (2.8, .8), (4, 0)])]); P = T + d * np.array([np.sin(a) * np.cos(el), -np.cos(a) * np.cos(el), np.sin(el)]); hd = np.append(s.p(s.u(t)), .5)
        return P, T, (0, 0, 1), 37., np.linalg.norm(P - hd), .42
    # gecis penceresi: turuncu karo
    def tile(s, t):
        k = 5; u = s.u(t) - k; p, a, sc, z = s.seg_m(t, k); a = 0.; n, uu = FACES[4]; n, uu = np.array(n, float), np.array(uu, float); v = np.cross(n, uu); q = .90 / 6; c = n * (.45 + .021) + uu * (2.5 * q - .45) + v * (2.5 * q - .45)
        R_ = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); f = lambda x: R_ @ (x * sc) + np.array([*p, z]); h = q * .345; return f(c), R_ @ n, [f(c + uu * h * i + v * h * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], R_ @ uu
    def _dive(s, t, k, tin):
        c = s.cam(t); u = np.clip(1 - (tin - t) / s.dive, 0, 1)
        if u <= 0: return c
        p, n, _, ax = s.tile(t); pos, tgt, up, lens, foc, fst = c; pos, tgt, up = map(lambda a: np.asarray(a, float), (pos, tgt, up)); d0 = np.linalg.norm(pos - p); d = np.exp(np.log(d0) * (1 - u ** 1.5) + np.log(.075) * u ** 1.5); P = p + slerp(pos - p, n, float(ss(.05, .9, u))) * d; T = tgt + (p - tgt) * float(ss(0, .55, u)); f = unit(T - P)
        cands = [unit(np.cross(x, -n)) for x in (ax, -ax, np.cross(n, ax), -np.cross(n, ax))]; r0 = unit(np.cross(f, up)); upd = max(cands, key=lambda q: q @ unit(np.cross(r0, f)))
        U = slerp(unit(np.cross(r0, f)), upd, float(ss(0, 1, u))); return P, T, U, lens, max(np.linalg.norm(p - P), .02) if u > .4 else foc + (np.linalg.norm(p - P) - foc) * u / .4, fst + 12 * u
    def portal_json(s, t, k): return dict(own=s.project(s.tile(t)[2]), nb=[])
