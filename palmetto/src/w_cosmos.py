"""Evren 1: Kozmos. Halkali gezegenin cevresine dolanmis dev yilan; benekler yildiz gibi yanar."""
from shot import *; import mats
from nodes import material, world
TILT = np.array([.42, -.16])      # halka duzlemi egimi
def rmat(ax, ay):
    cx, sx, cy, sy = np.cos(ax), np.sin(ax), np.cos(ay), np.sin(ay)
    return np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
SUNP = np.array([5.2, 36., 6.6]); SUN = tuple(unit(SUNP + np.array([4., 0, 5.]))); RM = rmat(*TILT); PR = 1.28
def planet():
    m, g = material('planet'); P = g.coord('Object'); x, y, z = P.xyz()
    w = g.noise(g.vec(x * 1.2, y * 1.2, z * 5), 1.6, 6, .62) - .5; w2 = g.noise(g.vec(x * 3, y * 3, z * 16), 1.4, 5, .6) - .5
    lat = z / PR + w * .16 + w2 * .075
    c = g.ramp(lat * .5 + .5, [(.0, (.03, .05, .16)), (.13, (.05, .16, .30)), (.22, (.30, .46, .52)), (.29, (.70, .62, .52)), (.35, (.10, .24, .38)), (.41, (.05, .10, .28)), (.46, (.78, .58, .46)), (.50, (.86, .74, .62)), (.55, (.30, .22, .42)), (.63, (.06, .16, .34)), (.70, (.50, .58, .62)), (.77, (.10, .20, .40)), (.86, (.05, .09, .26)), (1, (.03, .04, .14))])
    storm = g.length(g.vmath('SUBTRACT', g.vec(x * 1., y * 1., z * 1.9), (.75 * PR, -.60 * PR, -.42 * PR)))
    c = g.mix(c, (.62, .30, .20), storm.ss(.30, .12) * .85); f = g.facing(.35); lit = g.dot(g.normal(), SUN).ss(-.35, .55)
    b = g.principled(Base_Color=c, Roughness=.7, Specular_IOR_Level=.15, Emission_Color=(.10, .34, .85), Emission_Strength=(f ** 4.) * .7 * lit + .012); g.out(b)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=110, radius=PR); o = bpy.context.object; o.data.shade_smooth(); o.data.materials.append(m); o.matrix_world = Matrix(RM.tolist()).to_4x4(); s = o
    m, g = material('atmo'); f = g.facing(.5); a = f.ss(1.0, .80) * f.ss(.30, .86); lit = g.dot(g.normal(), SUN).ss(-.45, .50); g.out(g.addsh(g.transp(), g.emit(g.mix((.9, .30, .12), (.14, .42, 1.), lit.ss(.10, .75)), a * lit * 1.7 * (1 - g.node('ShaderNodeNewGeometry', out='Backfacing'))))); bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=80, radius=PR * 1.03); o = bpy.context.object; o.data.shade_smooth(); o.data.materials.append(m); o.visible_shadow = False; return s
def ring():
    m, g = material('ring'); x, y, z = g.coord('Object').xyz(); r = (x * x + y * y).sqrt()
    n = g.noise(g.vec(r * 1.0, 0, 0), 9., 7, .72); d = (n - .36) * 2.6; gap = ((r - 2.36).abs().ss(.015, .05)); a = (d.clamp() * gap * r.ss(1.62, 1.74) * r.ss(3.02, 2.86)).clamp()
    c = g.mix((.95, .66, .38), (.70, .74, .92), g.noise(g.vec(r, 1, 0), 3.4, 4).ss(.36, .64)); fine = g.noise(g.vec(r, 4, 0), 60., 3, .7).ss(.30, .62); a = a * (.35 + fine * .65); dif = g.node('ShaderNodeBsdfDiffuse', {'Color': c}); tr = g.node('ShaderNodeBsdfTranslucent', {'Color': c}); g.out(g.mixsh(g.transp(), g.addsh(g.mixsh(dif, tr, .6), g.emit(c, .10)), a * .85))
    n = 260; p = np.linspace(0, 2 * np.pi, n, endpoint=False); V = [(np.cos(a) * r, np.sin(a) * r, 0) for r in (1.6, 3.05) for a in p]; o = mesh('ring', V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m); o.matrix_world = Matrix(RM.tolist()).to_4x4()
def rocks(body):
    r = np.random.default_rng(4); rk = []; m, g = material('rock'); q = g.node('ShaderNodeObjectInfo', out='Random'); P = g.coord('Object'); g.out(g.principled(Base_Color=g.mix((.75, .62, .50), (.86, .90, .98), q), Roughness=.6, Normal=g.bump(g.noise(P, 5., 4), .7, .1)))
    for k in range(6):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); o = bpy.context.object; v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); off = r.uniform(0, 50, 3)
        d = .55 + .9 * fbm2(v[:, 0] * 1.4 + off[0] + v[:, 2], v[:, 1] * 1.4 + off[1] - v[:, 2] * .7, k, 3); v = v * d[:, None] * r.uniform(.65, 1.2, 3); o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); o.data.materials.append(m); rk.append(o)
    n = 34000; rr = np.sqrt(r.uniform(1.66 ** 2, 3.05 ** 2, n)); keep = (np.abs(rr - 2.36) > .035); rr = rr[keep]; n = len(rr); a = r.uniform(0, 2 * np.pi, n); P = np.stack([rr * np.cos(a), rr * np.sin(a), r.normal(0, .022, n)], 1) @ RM.T
    S = .0022 + .013 * r.random(n) ** 7; P2 = r.uniform(-1, 1, (90, 3)) * [7, 7, 3]; ok = np.linalg.norm(P2, axis=1) > 3.3; P2 = P2[ok]; P = np.vstack([P, P2]); S = np.r_[S, .02 + .07 * r.random(len(P2)) ** 3]
    d = np.min(np.stack([np.concatenate([np.linalg.norm(P[j:j + 2000, None] - body[None, i::12], axis=-1).min(1) for j in range(0, len(P), 2000)]) for i in range(0, 12, 4)]), 0); k = d > .235; P, S = P[k], S[k]                 # govdenin gectigi yer acik
    return scatter('rocks', P, r.uniform(0, 6.3, (len(P), 3)), S, rk)
def sky(s):
    w, g = world(s); D = g.coord('Generated'); n1 = g.noise(D, 1.7, 8, .60, .8); n2 = g.noise(g.vmath('ADD', D, (5, 3, 1)), 2.6, 8, .62, 1.2); n3 = g.noise(g.vmath('ADD', D, (1, 8, 4)), 1.1, 4)
    c = g.mix((.0015, .002, .007), (.13, .035, .26), n1.ss(.42, .72)); c = g.mix(c, (.50, .10, .22), (n2.ss(.54, .80) * n3.ss(.40, .62)) * .8); c = g.mix(c, (.02, .17, .26), (n1.ss(.58, .40) * n2.ss(.48, .72)) * .7); c = g.mix(c, (.001, .001, .003), g.noise(D, 3.4, 9, .7, .5).ss(.52, .70) * .75)
    def stars(k, th, st, sd):
        v = g.vmath('ADD', D, (sd, sd * .3, 0)); d = g.voronoi(v, k); q = g.node('ShaderNodeTexWhiteNoise', {'Vector': g.voronoi(v, k, out='Position')}); return d.lt(th) * q.gt(.55) * (q - .5) ** 2. * st, q
    a, q = stars(60., .040, 22., 0); b, _ = stars(120., .060, 5., 3); e, _ = stars(17., .016, 90., 7)
    st = a + b + e; e = g.mix((1, .78, .55), (.65, .80, 1), (q - .62) * 2.6); g.out(g.addsh(g.node('ShaderNodeBackground', {'Color': c, 'Strength': 1.0}), g.node('ShaderNodeBackground', {'Color': e, 'Strength': st})), kind='ShaderNodeOutputWorld')
class Shot_(Shot):
    name = 'cosmos'; dive = .9
    def setup(s, res, pct, spp):
        s.sc, s.cam_o = reset(res, pct, spp); s.sn = Snake(lod=1); s.sn.setmat(mats.body(sss=.12, emis=((1., .115, .004), 1.5)), mats.skin(), mats.headm(s.sn, .12), mats.eye(), mats.tongue())
        planet(); ring(); sky(s.sc)
        a = np.linspace(-2.5 * np.pi, 1.10 * np.pi, 90); r = 2.02 + .10 * np.sin(a * 2.3) + .9 * ss(.20 * np.pi, 1.1 * np.pi, a) ** 1.3 + .7 * ss(-1.6 * np.pi, -2.5 * np.pi, a)
        inc = -.62; x, y = r * np.cos(a - np.pi / 2), r * np.sin(a - np.pi / 2); z = 1.08 * np.sin(a + .9) + .30 * np.sin(a * 2.) + .21 * np.sin(a * 4.6 + .4); P = np.stack([x, y, z], 1); up = unit(P * [1, 1, .8])
        s.path = Path(spline(P), spline(up)); s.u0 = float(np.interp(-.26 * np.pi, np.repeat(a, 1), np.linspace(0, s.path.len, 90)))
        rocks(s.path.p[::3]); light('SUN', tuple(np.array(SUN) * 8), (0, 0, 0), 10., .012, (1, .84, .64)); light('SUN', (5, -4, -3), (0, 0, 0), .10, .3, (.42, .55, 1)); ky = light('AREA', (-1.6, -5.2, 6.6), (0, -1.5, 0), 620, 1.6, (1, .97, .92)); k2 = light('AREA', (3.5, -5.5, -4.2), (0, -1, 0), 170, 2.5, (.40, .45, 1))
        lc = bpy.data.collections.new('yilan_isik'); [lc.objects.link(o) for o in s.sn.objs]; ky.light_linking.receiver_collection = lc; k2.light_linking.receiver_collection = lc
        bm, g = material('sun'); g.out(g.emit((1, .85, .62), 200)); bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=.42, location=SUNP); o = bpy.context.object; o.data.shade_smooth(); o.data.materials.append(bm); o.visible_diffuse = o.visible_glossy = False; o.visible_shadow = False
        s.portal_out = s.pick(3.2, .22); s.cam_o.data.dof.use_dof = True
    def wob(s, t): return lambda q, C, U: U * (.055 * np.sin(q * 2.1 - t * 4.2) * ss(.3, 2., q))[:, None]
    def fr(s, t): return frames(s.path, s.u0 + .86 * t, lift=False, wob=s.wob(t), pitch=.12, yaw=.10 * np.sin(t * 1.7))
    def tongue(s, t): return s.flick(t, [1.35, 2.0])
    def cam(s, t):
        a = key(t, [(-1, -.62), (0, -.50), (1.1, -.24), (2.4, .06), (4, .24)]); d = key(t, [(-1, 7.6), (0, 7.9), (1.1, 7.0), (2.6, 5.2), (4, 4.3)]); h = key(t, [(-1, 2.9), (0, 2.6), (1.2, 1.75), (2.6, .95), (4, .6)])
        P = np.array([np.sin(a) * d, -np.cos(a) * d, h]); T = np.array([key(t, [(0, .15), (3, .45)]), 0, key(t, [(0, .1), (3, -.05)])]); hd = at(s.fr(t), .2); w = key(t, [(-1, .12), (0, .15), (2.6, .52), (4, .5)]); T = T * (1 - w) + hd * w
        return P, T, (0, 0, 1), key(t, [(-1, 30), (0, 33), (2.6, 38), (4, 42)]), np.linalg.norm(P - hd), 11.
