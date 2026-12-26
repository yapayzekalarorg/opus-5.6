"""Evren 3: Murekkep. Sumi-e daglari; yilan sisin icinden ejder gibi gecer. Beyaz gövde = bosluk, tek renk: benekler."""
from shot import *; import mats
from nodes import material, world
def paper_ink(g, v): return g.mix((.80, .765, .69), (.012, .013, .017), v)
def body_ink(head=False, sn=None):
    m, g = material('inkbody' + str(head)); f = g.facing(.5); P = g.coord('Object')
    n = g.noise(P, 7., 4, .7); n2 = g.noise(P, 45., 3, .8)
    if head:
        u, v, d = g.attr('huv').xyz(); t = g.raw('ShaderNodeTexImage', {'Vector': g.vec(v, u, 0)}); t.image = mats.np_image('hc', sn.headcol); t.extension = 'EXTEND'; c0 = g.node('ShaderNodeSeparateColor', {0: t.outputs[0]}, 0); r_, g_, b_ = [type(c0)(g.nt, o) for o in c0.o.node.outputs[:3]]
        D = np.minimum(sn.headD['D'], sn.headD['DM'] * .55); hh = np.exp(-(D / .0012) ** 1.5); im = mats.np_image('hi', np.repeat(np.concatenate([hh[:, ::-1], hh], 1)[..., None], 3, 2)); t2 = g.raw('ShaderNodeTexImage', {'Vector': g.vec(v, u, 0)}); t2.image = im; t2.extension = 'EXTEND'
        line = g.node('ShaderNodeSeparateColor', {0: t2.outputs[0]}, 0) * (n + .25).clamp() * .9; red = (r_ - b_ * 1.6).ss(.12, .30); dark = (1 - r_ * 2.0).clamp() * (1 - red) * .8
    else:
        col, mask, (x, v, kind, r1, r2, r3, t) = mats.fleck_nodes(g); is3 = (t - 3).abs().lt(.3)
        edge = (x.ss(.36, .70) * .9).max(v.abs().ss(.62, 1.05) * x.ss(-.35, .2)) * (1 - kind) + kind * x.ss(.75, 1.1) * .8
        line = edge * (n.ss(.36, .60) * .75 + .10) * (.6 + r1 * .6); red = mask * (1 - is3); dark = mask * is3 * .8
    rim = (f + (n - .5) * .34).ss(.36, .60); sh = g.dot(g.normal(), (.25, -.35, .9)).ss(.30, -.75)                    # firca konturu + alt golge yikamasi
    ink = (rim * .95 + line * .85 + sh * .70 * (.6 + n * .7) + dark).clamp(); base = paper_ink(g, ink ** 1.15)
    wash = g.mix((.78, .055, .012), (.55, .02, .008), n2.ss(.35, .65)); wash = g.mix(wash, (.90, .24, .05), n.ss(.52, .66) * .7)
    g.out(g.emit(g.mix(base, wash, red * .96), 1.)); return m
class Shot_(Shot):
    name = 'ink'; dive = .9
    def setup(s, res, pct, spp):
        s.sc, s.cam_o = reset(res, pct, spp, view='Standard', look=None, bounces=(2, 0, 0, 0)); s.sn = Snake(lod=1); b, h = body_ink(), body_ink(True, s.sn)
        e, g = material('inkeye'); T, H, _ = g.attr('euv').xyz(); g.out(g.emit(g.mix((.01, .01, .012), (.62, .60, .55), T.ss(.40, .46) * (1 - T.ss(.72, .86))), 1.)); s.sn.setmat(b, b, h, e, e)
        s.val = []; r = np.random.default_rng(8)
        # yol: katmanlarin arasindan kivrila kivrila (derinlikte de) gecer
        u = np.linspace(-1.9, 1.35, 60); x = 6.6 * u; z = 1.15 + 1.05 * np.sin(u * 4.6 + .7) + .35 * np.sin(u * 9 + 1); y = .75 + 1.55 * np.sin(u * 4.6 + 1.75); P = spline(np.stack([x, y, z], 1)); s.path = Path(P); s.u0 = s.path.len * .575
        def plane(y, f, a0, seedk, dark, mist, sx, sc, off, tex=1.):
            """Bir dag katmani: ust kontur kalin firca, asagi dogru sise karisir; murekkep yayilarak belirir."""
            m, g = material(f'mt{seedk}'); X, _, Z = g.pos().xyz(); xs = np.linspace(-16, 16, 2600); q = np.random.default_rng(seedk * 7 + 1); ht = np.full(len(xs), -9.)
            for c in np.arange(-15, 15, 2.3 / sc ** .5 + .3):                     # dik karst zirveleri: yaslanmis, basamakli kuleler
                c = c + q.normal(0, .8); wd = q.uniform(.55, 1.35) * a0 * .78; hh = f + a0 * (q.beta(1.5, 1.7) * 2.1 - .75); u_ = (xs - c) / wd; u_ = u_ + .22 * np.sin(u_ * 1.7 + q.uniform(0, 6)); ht = np.maximum(ht, hh - a0 * 1.9 * np.abs(u_) ** q.uniform(1.25, 2.3) * q.uniform(.55, 1.))
            sm = np.convolve(np.pad(ht, 90, 'edge'), np.hanning(181) / np.hanning(181).sum(), 'valid'); ht = np.maximum(ht, sm - .10); ht = ht + (fbm2(xs * 2.1, 0 * xs, seedk, 6, .62) - .5) * .55 * a0 + (fbm2(xs * 13, 0 * xs + 4, seedk + 40, 3) - .5) * .10
            d = g.attr('ht', 'Fac') - Z
            w = g.noise(g.vec(X * 1.2, Z * .45, seedk), 2.2, 6, .68); w2 = g.noise(g.vec(X * 7 + d * 2.0, Z * 1.6, seedk), 1.2, 6, .75); br = g.noise(g.vec(X * 15, Z * 2.2 + X * 4, seedk), 1.0, 5, .8)
            body = (1 - (d / mist)).clamp() ** 1.25; edge = d.ss(.16 * sc, 0.) * (.25 + br * .5); dots = (g.voronoi(g.vec(X, Z, seedk), 7.).ss(.34, .16) * (d + .05).ss(-.03, .02) * d.ss(.34, .10) * g.noise(g.vec(X * .9, 0, seedk), 1.).ss(.50, .62)); st = br.ss(.50, .62) * w2.ss(.42, .60) * (1 - d / (mist * .8)).clamp() * .75 * tex
            ink = (dark * body * (.42 + w * 1.05) + edge * dark + st * dark * 1.15 + dots * dark * .8).clamp(); inside = d.ss(-.012, .03) * (1 - (d / (mist * 1.25)).ss(.55, 1.))
            tv = g.val(1., 'reveal'); rv = (tv * 1.5 - .25 - (g.noise(g.vec(X * .55, Z * .55, seedk + 9), 1.6, 7, .62) - .5) * 1.1 - (X * .035)).ss(0, .10); s.val.append((m, seedk))
            a = inside * rv * (.45 + .55 * (ink * 1.6).clamp()); g.out(g.mixsh(g.transp(), g.emit(paper_ink(g, ink), 1.), a)); Xg, Zg = np.meshgrid(xs, [-4., 9.], indexing='ij'); grid(f'mt{seedk}', Xg, Xg * 0 + y, Zg, m, dict(ht=np.stack([ht, ht], 1)))
        plane(9.5, 3.3, 1.45, 1, .34, 3.2, .20, 1.2, 3.); plane(6.4, 2.2, 1.6, 2, .62, 3.0, .27, 1.1, 8.4); plane(3.6, .95, 1.55, 3, .92, 2.8, .36, 1., 1.7); plane(1.05, -.45, 1.25, 4, 1.1, 2.4, .50, .9, 5.2); plane(-1.55, -1.75, 1.0, 5, 1.25, 2.2, .62, .8, 11.)
        # gokyuzu: koyu yikanmis kagit; kirmizi gunes; sis
        m, g = material('sky'); X, _, Z = g.pos().xyz(); n = g.noise(g.vec(X * .16, Z * .30, 2), 1.5, 7, .62, .7); n2 = g.noise(g.vec(X * .7, Z * .7, 5), 1.5, 6, .7); v = (.36 + (n - .5) * 1.15 + (Z - 2.) * .045 + (n2 - .5) * .12).clamp() * .82
        dx, dz = X - 3.1, Z - 4.75; rr = (dx * dx + dz * dz).sqrt() + (g.noise(g.vec(X, Z, 0), 2.2, 5, .7) - .5) * .10; sun = rr.ss(1.42, 1.36); ed = rr.ss(1.20, 1.38) * .35; c = paper_ink(g, v); c = g.mix(c, g.mix((.80, .045, .010), (.50, .018, .008), ed + (n2 - .5) * .9), sun * (.98 - n * .15)); g.out(g.emit(c, 1.)); mesh('sky', [(-34, 13, -12), (34, 13, -12), (34, 13, 20), (-34, 13, 20)], [(0, 1, 2, 3)], m)
        for k, (y, z0, op) in enumerate([(5., .9, .55), (2.3, -.1, .62), (-.6, -1.3, .60)]):
            m, g = material(f'mist{k}'); X, _, Z = g.pos().xyz(); tv = g.val(0., 'drift'); n = g.noise(g.vec(X * .22 + tv * .12 * (k + 1), Z * .62, k * 5.), 1.6, 6, .6); a = n.ss(.40, .68) * (1 - ((Z - z0).abs() / 1.5)).clamp() ** 1.4 * op; g.out(g.mixsh(g.transp(), g.emit((.80, .765, .69), 1.), a)); s.val.append((m, 0)); mesh(f'mist{k}', [(-18, y, -5), (18, y, -5), (18, y, 7), (-18, y, 7)], [(0, 1, 2, 3)], m)
        # firca kuslari ve on planda bambu
        m, g = material('ink'); g.out(g.emit((.014, .015, .019), 1.)); s.birds = []
        for k in range(7):
            V, F = [], []; 
            for sd in (1, -1):
                for i in range(7): t = i / 6; b = len(V); x_ = sd * .34 * t; zz = .16 * np.sin(np.pi * t * .8) - .03 * t; w = .030 * (1 - t) ** .7 + .002; V += [(x_, 0, zz + w), (x_, 0, zz - w * .4)]; F += [(b - 2, b - 1, b + 1, b)] if i else []
            o = mesh(f'bird{k}', V, F, m); o.location = (-3.4 + k * .62 + r.normal(0, .15), 8.5, 5.5 + abs(k - 3) * -.26 + r.normal(0, .08)); s.birds.append((o, r.uniform(0, 6)))
        s.portal_out = s.pick(3.0, -.28); s.cam_o.data.dof.use_dof = False
    def wob(s, t): return lambda q, C, U: np.stack([0 * q, .05 * np.sin(q * 1.7 - t * 3.), .085 * np.sin(q * 1.35 - t * 3.6)], 1) * ss(.2, 1.6, q)[:, None]
    def fr(s, t): return frames(s.path, s.u0 + 1.30 * t, lift=False, wob=s.wob(t), pitch=.10 + .08 * np.sin(t * 2), yaw=-.22)
    def tongue(s, t): return s.flick(t, [1.1, 1.75], amp=1.2)
    def apply(s, t):
        for m, k in s.val:
            for nm, v in (('reveal', float(np.clip((t + .55) / 1.7 - (5 - k) * .055, 0, 1.4))), ('drift', t)):
                n = m.node_tree.nodes.get(nm)
                if n: n.outputs[0].default_value = v
        for o, ph in s.birds: o.scale = (1, 1, .35 + .9 * np.sin(t * 7 + ph)); o.location.x += 0
    def cam(s, t):
        hd = at(s.fr(t), .5); d = key(t, [(-1, 7.6), (0, 7.4), (1.5, 4.8), (3, 4.0), (4, 3.9)]); w = key(t, [(-1, .45), (0, .5), (1.5, .9), (4, .9)]); T = np.array([hd[0] * w + key(t, [(0, .3), (1.6, -.55), (4, -1.2)]), 1., key(t, [(0, 1.8), (1.6, 1.75), (4, 1.55)]) + (hd[2] - 1.3) * key(t, [(0, .25), (1.6, .62), (4, .6)])]); P = T + np.array([key(t, [(0, -1.0), (4, .7)]), -d, key(t, [(0, .35), (4, .15)])])
        return P, T, (0, 0, 1), 35., 8., 8.
