"""Evren 4: Derin deniz. Benekler biyolüminesan; dev denizanalari, deniz kari, isik huzmeleri."""
from shot import *; import mats
from nodes import material, world
def bell(n=44, m=72):
    t = np.linspace(0, 1, n); ph = np.linspace(0, 2 * np.pi, m, endpoint=False); T, H = np.meshgrid(t, ph, indexing='ij'); i = np.arange(n * m).reshape(n, m); j = np.roll(i, -1, 1); return T, H, np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)
class Jelly:
    """Atarak yuzen denizanasi: can + kivircik kollar + ince dokunaclar; her karede yeniden hesaplanir."""
    def __init__(s, k, loc, sc, hue, ph, rng):
        s.loc, s.sc, s.ph = np.array(loc, float), sc, ph; s.T, s.H, F = bell(); m, g = material(f'jb{k}'); t, h = g.attr('jt', 'Fac'), g.attr('jh', 'Fac'); f = g.facing(.45); rib = ((h * 16).sin() * .5 + .5) ** 6
        a = (f ** 1.7 * .50 + rib * .20 * t + t.ss(.90, 1.) * .55 + .045).clamp(); c = g.mix(hue, (.85, .95, 1.), f ** 4 * .5 + t.ss(.92, 1.) * .4); s.em = g.val(1., 'pulse'); fog = (g.pos().xyz()[1] * -.075).exp(); core = t.ss(.42, .05) * .9; g.out(g.addsh(g.transp((.93, .96, .98)), g.emit(g.mix(c, (1., .42, .20), core * .55), (a + core * .28) * s.em * .92 * fog)))
        s.bell = s.mk(f'jb{k}', s.T.size, F, m, dict(jt=s.T, jh=s.H)); m2, g = material(f'jt{k}'); t = g.attr('jt', 'Fac'); s.em2 = g.val(1., 'pulse'); g.out(g.addsh(g.transp(), g.emit(g.mix(hue, (.9, .85, 1.), .25), (1 - t) ** 1.3 * .50 * s.em2 * (((t * 40).sin() * .5 + .5) * .6 + .5))))
        s.nt, s.ns, s.na = 26, 46, 7; s.az = np.concatenate([np.linspace(0, 2 * np.pi, s.nt, endpoint=False), np.linspace(0, 2 * np.pi, s.na, endpoint=False)]); s.ln = np.concatenate([rng.uniform(2.2, 4.2, s.nt), rng.uniform(1.6, 2.4, s.na)]); s.p2 = rng.uniform(0, 6.3, s.nt + s.na); N = s.nt + s.na; i = np.arange(N * s.ns * 2).reshape(N, s.ns, 2)
        F = np.stack([i[:, :-1, 0], i[:, :-1, 1], i[:, 1:, 1], i[:, 1:, 0]], -1).reshape(-1, 4); tt = np.broadcast_to(np.linspace(0, 1, s.ns)[None, :, None], (N, s.ns, 2)); s.ten = s.mk(f'jt{k}', N * s.ns * 2, F, m2, dict(jt=tt)); s.hue = hue
    def mk(s, nm, n, F, m, at_):
        me = bpy.data.meshes.new(nm); me.vertices.add(n); F = F.astype(np.int32); me.loops.add(F.size); me.polygons.add(len(F)); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
        for k, v in at_.items(): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(v, np.float32).ravel())
        o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); o.visible_shadow = False; return o
    def update(s, t):
        w = t * 2.6 + s.ph; pu = .5 + .5 * np.sin(w); op = .82 + .26 * pu; a = s.T * np.pi * .56 * (.90 + .16 * pu); r = np.sin(a) * op * (1 + .035 * np.sin(s.H * 16) * s.T ** 3); z = np.cos(a) * (1.02 - .18 * pu) - .10 * s.T ** 6 * np.sin(w - .8); c = s.loc + np.array([.10 * np.sin(t * .5 + s.ph), 0, .16 * t + .10 * np.sin(w - 1.2)]) 
        P = np.stack([r * np.cos(s.H), r * np.sin(s.H), z], -1) * s.sc + c; s.bell.data.attributes['position'].data.foreach_set('vector', P.astype(np.float32).ravel()); s.bell.data.update()
        q = np.linspace(0, 1, s.ns)[None]; az = s.az[:, None]; big = (np.arange(len(s.az)) >= s.nt)[:, None]; r0 = np.where(big, .22, op * .93); L_ = s.ln[:, None]; z = np.where(big, .25, np.cos(np.pi * .56) * .9) - q * L_; sw = (.05 + .32 * q) * np.sin(q * 7 - w * 1.0 + s.p2[:, None]); sw2 = (.04 + .22 * q) * np.cos(q * 5 - w * .8 + s.p2[:, None] * 2); rr = r0 * (1 - .45 * q)
        x, y = rr * np.cos(az) + sw * np.cos(az) - sw2 * np.sin(az), rr * np.sin(az) + sw * np.sin(az) + sw2 * np.cos(az); wd = np.where(big, .085 * (1 - q * .8) * (1 + .5 * np.sin(q * 46 + s.p2[:, None])), .0085 * (1 - q * .7)); C = np.stack([x, y, z], -1); tw = q * 9 + az + s.p2[:, None]; D = np.stack([np.cos(tw) * wd, np.sin(tw) * wd, 0 * wd], -1)
        P = np.stack([C - D, C + D], 2) * s.sc + c; s.ten.data.attributes['position'].data.foreach_set('vector', P.astype(np.float32).ravel()); s.ten.data.update(); e = .55 + .9 * pu ** 2; s.em.o.default_value = e; s.em2.o.default_value = e
class Shot_(Shot):
    name = 'abyss'; dive = .9
    def setup(s, res, pct, spp):
        s.sc, s.cam_o = reset(res, pct, spp); s.sc.cycles.transparent_max_bounces = 32; s.sn = Snake(lod=1); r = np.random.default_rng(21)
        # govde boyunca kayan isik dalgasi: benekler sirayla parlar
        b = mats.body(sss=.35, rough=.28); g = mats_g(b); pr = [n for n in b.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; col, mask, (x, v, kd, r1, r2, r3, tt) = mats.fleck_nodes(g); k = g.attr('fleck').xyz()[1]; s.ph = g.val(0., 'ph'); wave = ((k * .075 + s.ph).sin() * .5 + .5) ** 3; ec = g.mix((1., .10, .004), (1., .28, .02), r1); g.nt.links.new(g.mix((.0, .0, .0), ec, mask).o, pr.inputs['Emission Color']); g.nt.links.new((wave * 6.5 + .8).o, pr.inputs['Emission Strength'])
        s.sn.setmat(b, mats.skin(), mats.headm(s.sn, .3), mats.eye(.15), mats.tongue())
        w, g = world(s.sc); z = g.coord('Generated').xyz()[2]; g.out(g.node('ShaderNodeBackground', {'Color': g.ramp(z * .5 + .5, [(0, (.0006, .0014, .006)), (.42, (.001, .007, .022)), (.62, (.002, .030, .062)), (.86, (.008, .115, .175)), (1, (.03, .24, .30))]), 'Strength': 1.}), kind='ShaderNodeOutputWorld')
        w_ = np.linspace(-3, 21, 70); P = np.stack([1.75 * np.sin(.60 * w_ - 2.717) * ss(24, 13, w_) + .9 * ss(14, 20, w_), 15. - w_, .55 + .75 * np.sin(.43 * w_ + .4) + 1.1 * ss(10, 0, w_)], 1); s.path = Path(spline(P)); s.u0 = float(np.argmin(np.linalg.norm(s.path.p - np.array([-1.2, 2.3, .2]), axis=1))) * .02
        J = [((-3.7, 3.6, 1.0), .95, (.10, .50, 1.)), ((3.9, 5.4, 1.3), 1.30, (.50, .16, 1.)), ((.4, 14., 4.0), 1.7, (.06, .70, .85)), ((-6.4, 10.5, 2.9), 1.6, (.75, .15, .72)), ((7.2, 12., 3.6), 1.6, (.10, .50, 1.)), ((2.35, 1.7, -1.15), .50, (.10, .85, .8)), ((-1.95, .1, -1.12), .42, (.8, .25, .7))]; s.J = [Jelly(k, *j, r.uniform(0, 6.3), r) for k, j in enumerate(J)]
        m, g = material('snow'); q = g.node('ShaderNodeObjectInfo', out='Random'); g.out(g.emit(g.mix((.25, .62, .80), (.75, .92, 1.), q), .35 + q * .9)); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); o = bpy.context.object; o.data.materials.append(m); n = 5200; P = np.stack([r.uniform(-9, 9, n), r.uniform(-7, 13, n), r.uniform(-5, 6.5, n)], 1); s.snow = scatter('snow', P, r.uniform(0, 6, (n, 3)), .0035 + .016 * r.random(n) ** 5, [o]); s.snow.visible_shadow = False
        # yuzeyden inen huzmeler
        for k in range(9):
            m, g = material(f'ray{k}'); a = g.attr('v', 'Fac'); h = g.attr('t', 'Fac'); n = g.noise(g.vec(a * 5 + k * 3, h * .4, k), 1.4, 3); g.out(g.addsh(g.transp(), g.emit((.10, .52, .62), (1 - a.abs()) ** 2. * (1 - h) ** 1.5 * n.ss(.32, .72) * .115))); x0 = -9 + k * 2.2 + r.uniform(-.6, .6); y0 = 3 + 9 * r.random(); T, VV = np.meshgrid(np.linspace(0, 1, 12), np.linspace(-1, 1, 15), indexing='ij'); wd = r.uniform(.5, 1.5); X = x0 + VV * wd * (1 + 1.1 * T) - T * 3.4; Z = 9 - T * 14; q = grid(f'ray{k}', X, y0 + 0 * X, Z, m, dict(t=T, v=VV)); q.visible_shadow = q.visible_diffuse = q.visible_glossy = False
        light('AREA', (-1.5, 2, 8), (0, 1, 0), 640, 3, (.50, .86, 1.)); light('AREA', (5.5, 5.5, 1.), (0, .5, .4), 290, 2.0, (.62, .35, 1.)); light('AREA', (-2.6, -5.2, 2.6), (.4, 0, .5), 560, 1.6, (.74, .90, 1.)); s.portal_out = s.pick(3.3, .26); s.cam_o.data.dof.use_dof = True
    def wob(s, t): return lambda q, C, U: np.stack([.03 * np.sin(q * 2 - t * 4), 0 * q, .13 * np.sin(q * 1.9 - t * 4.6)], 1) * ss(.3, 2.2, q)[:, None]
    def fr(s, t): return frames(s.path, s.u0 + 1.25 * t, lift=False, wob=s.wob(t), pitch=.06, yaw=.12 * np.sin(t * 1.5))
    def tongue(s, t): return s.flick(t, [1.2, 1.9])
    def apply(s, t):
        for j in s.J: j.update(t)
        s.ph.o.default_value = -t * 5.2; s.snow.location = (.06 * t, 0, -.10 * t)
    def cam(s, t):
        hd = at(s.fr(t), .5); w = key(t, [(-1, .35), (0, .45), (2, .72), (4, .66)]); T = np.array([.1, 1.2, .55]) * (1 - w) + hd * w
        P = np.array([key(t, [(-1, -1.2), (0, -.9), (4, .9)]), key(t, [(-1, -4.2), (0, -4.6), (2, -4.3), (4, -4.4)]), key(t, [(-1, 2.6), (0, 2.3), (2.4, 1.35), (4, .95)])]); return P, T, (0, 0, 1), key(t, [(-1, 28), (0, 33), (2, 36), (4, 36)]), np.linalg.norm(P - hd), 3.2
def mats_g(m):
    from nodes import G
    return G(m.node_tree)
