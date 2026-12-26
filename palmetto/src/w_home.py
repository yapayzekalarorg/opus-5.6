"""Evren 0: Ev. Yosunlu orman tabani, sabah isigi, makro."""
from shot import *; import mats
from nodes import material, world, G
def ground(x, y): return .55 * fbm2(x * .35 + 3, y * .35 + 8, 1, 4) + .10 * fbm2(x * 1.7, y * 1.7, 9, 3) - .33

def blade_tuft(seed, n=16, h=.10, w=.007, spread=.05, curl=.6, seg=4):
    r = np.random.default_rng(seed); V, F = [], []
    for k in range(n):
        a = r.uniform(0, 2 * np.pi); p = np.array([np.cos(a), np.sin(a)]) * r.uniform(0, spread); d = np.array([np.cos(a + r.normal(0, .6)), np.sin(a + r.normal(0, .6))]); L_ = h * r.uniform(.6, 1.15); b = len(V); sd = np.array([-d[1], d[0]])
        for i in range(seg + 1):
            t = i / seg; ang = curl * t * r.uniform(.8, 1.2); x = L_ * t * np.sin(ang); z = L_ * t * np.cos(ang) - .01; ww = w * (1 - t) ** .6 * (.6 + .8 * t * (1 - t) * 2) + .0004
            c = p + d * x; V += [(*(c - sd * ww), z), (*(c + sd * ww), z + .001)]
            if i: q = b + 2 * i; F.append((q - 2, q - 1, q + 1, q))
    return V, F
def moss_mat(name, c0, c1, trans=.35):
    m, g = material(name); r = g.node('ShaderNodeObjectInfo', out='Random'); z = g.coord('Object').xyz()[2]; P = g.pos()
    n = g.noise(P, 1.3, 3); c = g.mix(c0, c1, (n - .35) * 2.2 + (r - .5) * .7); c = g.mix((c0[0]*.18, c0[1]*.18, c0[2]*.12), c, z.ss(-.01, .075))
    d = g.node('ShaderNodeBsdfDiffuse', {'Color': c}); t = g.node('ShaderNodeBsdfTranslucent', {'Color': g.mix(c, (.55, .75, .12), .35)}); gl = g.node('ShaderNodeBsdfGlossy', {'Color': (.7, .8, .6), 'Roughness': .45})
    g.out(g.mixsh(g.mixsh(d, t, trans), gl, .06)); return m
def leaf(seed):
    """Kuru yaprak: kivrik, damarli."""
    r = np.random.default_rng(seed); n, m = 22, 13; t = np.linspace(0, 1, n); v = np.linspace(-1, 1, m); T, VV = np.meshgrid(t, v, indexing='ij'); w = .17 * np.sin(np.pi * T ** .8) ** .8 * (1 + .10 * np.sin(T * 26)) * (1 - .3 * T)
    X = (T - .5) * .62; Y = VV * w; c = r.uniform(.5, 1.6); Z = c * Y ** 2 * 1.7 + r.uniform(-.5, .5) * X ** 2 + .02 * np.sin(T * 9 + r.uniform(0, 6)) + .05 * r.uniform(-1, 1) * VV * T
    return X, Y, Z, T, VV
def leaf_mat():
    m, g = material('leaf'); r = g.node('ShaderNodeObjectInfo', out='Random'); t, v = g.attr('t', 'Fac'), g.attr('v', 'Fac'); P = g.coord('Object')
    vein = ((t * 1.0 - v.abs() * .32) * 60).sin().ss(.86, 1.0) * .5 + v.abs().lt(.03) * .7
    c = g.ramp(r, [(0, (.24, .085, .022)), (.35, (.34, .14, .03)), (.65, (.16, .055, .02)), (1, (.42, .20, .045))]); c = g.mix(c, (.07, .025, .012), g.noise(P, 14., 4, .7).ss(.48, .72)); c = g.mix(c, (.45, .28, .12), vein * .5)
    d = g.principled(Base_Color=c, Roughness=.55, Normal=g.bump(vein, -.4, .006)); g.out(g.mixsh(d, g.node('ShaderNodeBsdfTranslucent', {'Color': g.mix(c, (.8, .35, .06), .4)}), .25)); return m
def fern(seed, n=26, L_=1.5):
    r = np.random.default_rng(seed); V, F = [], []; bend = r.uniform(.8, 1.4)
    def ax(t): a = bend * t; return np.array([L_ * t * np.sin(a) * .85, 0, L_ * t * np.cos(a * .9)])
    for i in range(n):
        t = .12 + .88 * i / n; c = ax(t); d = unit(ax(t + .02) - c); up = np.cross(d, [0, 1, 0]); ln = .42 * np.sin(np.pi * (t * .86 + .12)) ** 1.1
        for sd in (1, -1):
            dr = unit(np.array([0, sd, 0]) + d * .45); m = 9
            for k in range(m):                                        # yaprakciklar
                u = (k + .5) / m; p = c + dr * ln * u - up * .10 * ln * u * u; w = ln / m * .62; h = .085 * ln / .42 * (1 - u) ** .7 + .006; b = len(V)
                V += [p - dr * w, p + d * h * .7 - dr * w * .1, p + d * h * 1.0 + dr * w * .6, p + dr * w, p - d * h * .8 + dr * w * .5, p - d * h * .5 - dr * w * .2]; F.append((b, b+1, b+2, b+3, b+4, b+5))
    for i in range(n):                                                # sap
        t0, t1 = i / n, (i + 1) / n; a, b_ = ax(t0), ax(t1); b = len(V); w = .010 * (1 - t0 * .8); V += [a + [0, w, 0], a - [0, w, 0], b_ - [0, w, 0], b_ + [0, w, 0]]; F.append((b, b+1, b+2, b+3))
    return V, F
def mushroom():
    a = np.linspace(0, 1, 28); cap = np.stack([.13 * np.sin(a * np.pi / 2 * 1.08), .30 + .085 * np.cos(a * np.pi / 2 * 1.08) - .0], 1); under = np.stack([np.linspace(.128, .020, 12), np.linspace(.292, .305, 12)], 1); st = np.stack([np.linspace(.016, .024, 14) + .004 * np.sin(np.linspace(0, 3, 14)), np.linspace(.30, -.05, 14)], 1)
    pr = np.vstack([cap, under, st]); n = 40; ph = np.linspace(0, 2 * np.pi, n, endpoint=False); V = [(r_ * np.cos(p), r_ * np.sin(p), z) for r_, z in pr for p in ph]; i = np.arange(len(V)).reshape(len(pr), n); j = np.roll(i, -1, 1)
    F = np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4); return V, F

def uzak(a, b, n=2000):
    """Her a noktasinin b kumesine en kisa uzakligi; bellek sismesin diye parca parca."""
    return np.concatenate([np.min(np.linalg.norm(a[i:i + n, None] - b[None], axis=-1), 1) for i in range(0, len(a), n)])
def forest(focus_pts, seed=2):
    """Yilanin cevresinde orman tabani; yogunluk kameranin gezdigi yerde yuksek."""
    r = np.random.default_rng(seed); x = np.linspace(-14, 14, 420); y = np.linspace(-9, 16, 380); X, Y = np.meshgrid(x, y, indexing='ij')
    m, g = material('soil'); P = g.pos(); n = g.noise(P, 6., 6, .65); g.out(g.principled(Base_Color=g.mix((.010, .014, .006), (.035, .045, .012), n), Roughness=.85, Normal=g.bump(n, .8, .05))); grid('soil', X, Y, ground(X, Y), m)
    M1 = moss_mat('moss1', (.045, .13, .018), (.17, .30, .035)); M2 = moss_mat('moss2', (.09, .20, .02), (.33, .42, .05), .45)
    tufts = [mesh(f'tf{k}', *blade_tuft(k, 30, .085, .0055, .055, .9), M1) for k in range(4)] + [mesh(f'tg{k}', *blade_tuft(20 + k, 9, .17, .0055, .035, .7, 5), M2) for k in range(3)]
    fp = np.asarray(focus_pts); c = fp[r.integers(0, len(fp), 30000)]; o = r.normal(0, 1, (30000, 2)) * np.array([.75, .75]) * (1 + r.exponential(.5, (30000, 1))); xy = np.vstack([c[:, :2] + o, np.stack([r.uniform(-10, 10, 11000), r.uniform(-3, 9, 11000)], 1)])
    k = len(xy); z = ground(xy[:, 0], xy[:, 1]); pk = np.where(r.random(k) < .93, r.integers(0, 4, k), r.integers(4, 7, k))
    d = uzak(xy, fp[::3, :2]); keep = ~((d < .13)); sc = r.uniform(.7, 1.35, k) * (1 - .45 * (1 - ss(.12, .32, d)))      # govdenin altinda ezik
    R_ = np.stack([r.normal(0, .22, k), r.normal(0, .22, k), r.uniform(0, 6.3, k)], 1); scatter('moss', np.c_[xy, z][keep], R_[keep], sc[keep], tufts, pk[keep])
    LM = leaf_mat(); lv = []
    for k in range(6):
        Xl, Yl, Zl, T, VV = leaf(k); lv.append(grid(f'lf{k}', Xl, Yl, Zl, LM, dict(t=T, v=VV)))
    n = 210; xy = np.stack([r.uniform(-8, 9, n), r.uniform(-3, 6, n)], 1); d = uzak(xy, fp[::3, :2]); xy = xy[d > .42]; n = len(xy)
    scatter('leaves', np.c_[xy, ground(xy[:, 0], xy[:, 1]) + .075], np.stack([r.normal(0, .3, n), r.normal(0, .3, n), r.uniform(0, 6.3, n)], 1), r.uniform(.6, 1.15, n), lv)
    FM = moss_mat('fernm', (.035, .12, .02), (.13, .30, .03), .5); fs = [mesh(f'fr{k}', *fern(k), FM) for k in range(4)]; n = 120; xy = np.stack([r.uniform(-9, 10, n), r.uniform(1.6, 8, n)], 1)
    scatter('ferns', np.c_[xy, ground(xy[:, 0], xy[:, 1]) - .03], np.stack([r.normal(0, .2, n), r.normal(0, .2, n), r.uniform(0, 6.3, n)], 1), r.uniform(.55, 1.25, n), fs)
    mm, g = material('mush'); z = g.coord('Object').xyz()[2]; P = g.coord('Object'); c = g.mix((.80, .66, .48), (.62, .20, .035), z.ss(.300, .335)); g.out(g.principled(Base_Color=c, Roughness=.32, Subsurface_Weight=.6, Subsurface_Radius=(1, .45, .2), Subsurface_Scale=.05, Coat_Weight=.4, Coat_Roughness=.15)); mu = mesh('mu', *mushroom(), mm, True)
    n = 46; cl = np.stack([r.uniform(-7, 8, 9), r.uniform(.75, 3.2, 9)], 1)[r.integers(0, 9, n)] + r.normal(0, .22, (n, 2)); d = uzak(cl, fp[::3, :2]); cl = cl[d > .35]; n = len(cl)
    scatter('mushr', np.c_[cl, ground(cl[:, 0], cl[:, 1])], np.stack([r.normal(0, .12, n), r.normal(0, .12, n), r.uniform(0, 6, n)], 1), r.uniform(.45, 1.25, n), [mu])
    dm, g = material('drop'); g.out(g.mixsh(g.node('ShaderNodeBsdfGlossy', {'Roughness': .0}), g.transp((.96, 1, .97)), .72)); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=.011); dr = bpy.context.object; dr.data.shade_smooth(); dr.data.materials.append(dm)
    n = 2600; c = fp[r.integers(0, len(fp), n)][:, :2] + r.normal(0, .7, (n, 2)); d = uzak(c, fp[::3, :2]); c = c[d > .24]; n = len(c); scatter('drops', np.c_[c, ground(c[:, 0], c[:, 1]) + r.uniform(.055, .10, n)], np.zeros((n, 3)), r.uniform(.35, 1.1, n) ** 1.5, [dr])
    # uzak bokeh: yapraklarin arasindan sizan isik
    bs = []
    for k, (c, e) in enumerate([((1, .72, .30), 16), ((.75, 1, .38), 7), ((1, .50, .16), 12), ((.45, .85, .75), 5)]):
        bm, g = material(f'bk{k}'); g.out(g.emit(c, e)); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.05); q = bpy.context.object; q.data.materials.append(bm); bs.append(q)
    n = 260; P = np.stack([r.uniform(-16, 17, n), r.uniform(8, 15, n), r.uniform(.3, 7.5, n) ** 1.0], 1); scatter('bokeh', P, np.zeros((n, 3)), r.uniform(.4, 1.7, n), bs)

def lights(s, c):
    w, g = world(s); d = g.coord('Generated').xyz()[2]; bg = g.node('ShaderNodeBackground', {'Color': g.mix((.012, .028, .016), (.10, .20, .13), d.ss(-.1, .8)), 'Strength': .60})
    D = g.coord('Generated'); leafs = g.noise(D, 3.1, 5, .62).ss(.50, .56) * g.noise(g.vmath('ADD', D, (3, 1, 2)), 9., 4).ss(.42, .50); up = d.ss(.05, .55)
    sk = g.node('ShaderNodeBackground', {'Color': g.mix((.012, .03, .012), g.mix((1., .80, .50), (.62, .84, 1.), up), leafs * up), 'Strength': 1.7})
    g.out(g.mixsh(bg, sk, g.node('ShaderNodeLightPath', out='Is Glossy Ray')), kind='ShaderNodeOutputWorld')
    c = np.asarray(c); light('AREA', c + [2.6, 4.2, 2.7], c, 880, 1.5, (1, .66, .33)); light('AREA', c + [-3.8, 2.2, 3.4], c, 230, 1.6, (.74, 1, .70)); light('AREA', c + [-1.4, -3.6, 3.6], c, 135, 2.4, (.84, .91, 1.0)); light('AREA', c + [-3.0, -2.9, 2.3], c + [-2.4, 0, 0], 72, 1.6, (.95, .95, 1.0))

class Shot_(Shot):
    name = 'home'; dive = .95
    def setup(s, res, pct, spp):
        s.sc, s.cam_o = reset(res, pct, spp); s.sn = Snake(lod=2); mats.realistic(s.sn)
        x = np.linspace(-15, 9, 44); y = .62 * np.sin(x * .95 + .6) + .18 * np.sin(x * 2.1); p = spline(np.stack([x, y, 0 * x], 1))
        p[:, 2] = np.convolve(np.pad(ground(p[:, 0], p[:, 1]), 40, 'edge'), np.ones(81) / 81, 'valid') + .055; s.path = Path(p); s.u0 = s.path.len - 6.4
        forest(p[(p[:, 0] > -6.5) & (p[:, 0] < 6.5)][::8]); lights(s.sc, [1.0, 0, .2]); s.portal_out = s.pick(3.55, -.30); s.sc.camera.data.dof.use_dof = True
    def fr(s, t): return frames(s.path, s.u0 + .62 * t, yaw=.10 * np.sin(t * 1.3 + .5), pitch=key(t, [(-1, .16), (0, .16), (1.4, .24), (4, .18)]))
    def tongue(s, t): return s.flick(t, [.55, 1.15, 1.75])
    def cam(s, t):
        fr = s.fr(t); eye = at(fr, EYE_H * HL, -.075, .03)
        sv = key(t, [(0, .15), (.7, .16), (1.7, .55), (3.0, 3.1), (4, 3.6)]); off = key(t, [(0, (.02, -.30, .055)), (.22, (.024, -.313, .058)), (.80, (.16, -.82, .16)), (1.7, (.10, -1.25, .34)), (3.0, (-.05, -1.15, .62)), (4, (0, -1.0, .6))])
        P = rel(fr, sv, off, .45); T = at(fr, sv, 0, .0) + np.array([0, 0, key(t, [(0, .035), (.8, .02), (1.7, .06), (4, .03)])])
        foc = np.linalg.norm(P - (eye if t < .9 else eye * (1 - ss(.9, 1.7, t)) + at(fr, sv, -.12, .06) * ss(.9, 1.7, t)))
        return P, T, (0, 0, 1), key(t, [(0, 62), (1.7, 46), (4, 50)]), foc, key(t, [(0, 13), (.7, 7), (1.7, 4.5), (4, 6)])
