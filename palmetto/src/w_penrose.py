"""Evren 5: Imkansiz geometri. Yol 3B'de (1,1,1) yonunde yukselen sarmal; izometrik kamerada kapali Penrose ucgeni.
Yilan kendi kuyrugunu sonsuza dek kovalar ve her kirisde bir yuz doner."""
from shot import *; import mats
from nodes import material, world
N, H_, RO, RA = 4.75, .56, .20, .40          # kose araligi, kiris yari genisligi, kenar yuvarlama, donus yaricapi
ISO = unit(np.array([1., 1., 1.])); PERM = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float)       # x->y->z->x
def section(b):
    """b 0..1: +y yuz ortasindan +z yuz ortasina kiris kesiti cevresi -> (y,z,ny,nz)"""
    l1 = H_ - RO; la = np.pi * RO / 2; s = np.asarray(b) * (2 * l1 + la); a = np.clip((s - l1) / RO, 0, np.pi / 2)
    y = np.where(s < l1, H_, np.where(s > l1 + la, l1 - (s - l1 - la), l1 + RO * np.cos(a))); z = np.where(s < l1, s, np.where(s > l1 + la, H_, l1 + RO * np.sin(a))); return y, z, np.cos(a), np.sin(a)
def segment(n=150):
    th = np.linspace(0, np.pi / 2, 26, endpoint=False); A = np.stack([RA - RA * np.cos(th), np.full(26, H_), -RA + RA * np.sin(th)], 1); NA = np.tile([0., 1, 0], (26, 1))
    a = np.linspace(RA, N - RA, n, endpoint=False); y, z, ny, nz = section(ss(RA + .30, N - RA - .30, a)); return np.vstack([A, np.stack([a, y, z], 1)]), np.vstack([NA, np.stack([0 * a, ny, nz], 1)])
def helix(laps):
    P, U = [], []; p, u = segment(); off = np.zeros(3); M = np.eye(3)
    for k in range(3 * laps):
        P.append(p @ M.T + off); U.append(u @ M.T); off = off + M @ np.array([N, 0, 0]); M = PERM @ M
    return np.vstack(P), np.vstack(U)
def flat(name='flat', cols=None):
    """Yone gore duz pastel renk; arka yuzler gorunmez (yanilsamayi kapatan numara)."""
    m, g = material(name); n = g.normal(); x, y, z = n.xyz(); cx, cy, cz = cols or ((.80, .235, .20), (.115, .105, .27), (.93, .62, .40)); ax, ay, az = x.max(0) ** 2, y.max(0) ** 2, z.max(0) ** 2
    c = g.mix(g.mix((.05, .05, .14), cx, ax.ss(0, 1)), cy, ay.ss(0, 1)); c = g.mix(c, cz, az.ss(0, 1)); hi = 1 - (ax * ax + ay * ay + az * az); c = g.mix(c, (1., .86, .70), (hi * .55).clamp())
    P = g.pos(); tone = g.noise(P, .55, 2) - .5; c = g.mix(c, (.98, .50, .42), (tone * .55).clamp()); w = g.node('ShaderNodeTexCoord', out='Window').xyz(); c = g.mix(c, (.36, .10, .30), (1 - w[1]).ss(.45, 1.15) * .45)
    back = g.node('ShaderNodeNewGeometry', out='Backfacing'); g.out(g.mixsh(g.emit(c, 1.), g.transp(), back)); return m
def beam(mat):
    """Tam bir tur + iki ucta yarim kiris: tek parca, uclari acik L-koseli kutu profil."""
    V, F = [], []; off = np.zeros(3); M = np.eye(3)
    def rbox(c, d, r=.07, k=4):
        bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = d; bpy.ops.object.transform_apply(location=False, scale=True); return o
    obs = []
    for k in range(5):                                    # kiris ekseni; koseler birlesim (boolean yerine: kup zinciri tek hacim)
        a0, a1 = (N / 2 if k == 0 else -H_), (N + H_ if k < 4 else N / 2)
        if k == 4: a1 = N / 2
        c = M @ np.array([(a0 + a1) / 2, 0, 0]) + off; d = np.abs(M @ np.array([a1 - a0, 2 * H_, 2 * H_])); obs.append((c, d)); off = off + M @ np.array([N, 0, 0]); M = PERM @ M
        if k == 3: break
    # son yarim kiris
    c = M @ np.array([(-H_ + N / 2) / 2, 0, 0]) + off; d = np.abs(M @ np.array([N / 2 + H_, 2 * H_, 2 * H_])); obs[3 + 0:4] = [(c, d)] if False else obs[3:4]
    return obs
class Shot_(Shot):
    name = 'penrose'; dive = .8; ortho = True
    def setup(s, res, pct, spp):
        s.sc, s.cam_o = reset(res, pct, spp, look='AgX - Medium High Contrast', bounces=(4, 2, 2, 2)); s.sc.view_settings.view_transform = 'Khronos PBR Neutral'; s.sc.view_settings.look = 'None'; s.cam_o.data.type = 'ORTHO'; s.cam_o.data.clip_start = .01; s.cam_o.data.clip_end = 400; s.sn = Snake(lod=2); mats.realistic(s.sn)
        P, U = helix(5); s.path = Path(P, U); lap = s.path.len / 5; s.lap = lap; s.c0 = np.array([N * 2 / 3, N / 3, 0.]) - ISO * (ISO @ np.array([N * 2 / 3, N / 3, 0.])); s.fm = flat(); s.shadow_mat(); s.u0 = lap * 2.02
        s.build_beam(); s.shadow(); s.decor()
        w, g = world(s.sc); W = g.node('ShaderNodeTexCoord', out='Window').xyz(); lp = g.node('ShaderNodeLightPath', out='Is Camera Ray'); y = W[1] + (W[0] - .5) * .10; bg = g.ramp(y, [(0, (.33, .085, .23)), (.42, (.70, .235, .245)), (.78, (.93, .50, .33)), (1, (.98, .70, .47))]); d = ((W[0] - .5) * 1.78).abs(); g.out(g.node('ShaderNodeBackground', {'Color': g.mix((.95, .86, .90), bg, lp), 'Strength': g.mix((.80, .80, .80), (1, 1, 1), lp).xyz()[0]}), kind='ShaderNodeOutputWorld')
        light('SUN', (2., 6.5, 11), (0, 0, 0), 2.6, .10, (1, .90, .78)); s.portal_out = s.pick(4.05, .10); s.cam_o.data.dof.use_dof = False
    def build_beam(s):
        """Kiris profilini yol boyunca sur: her segment kendi eksen kutusu, koselerde ortak kup. Bevel ile yuvarlat."""
        back = -ISO * 26; import bmesh
        bm = bmesh.new(); off = np.zeros(3); M = np.eye(3); cells = {}
        g = np.array([-H_, H_, N - H_])                                   # kose kupu + govde olacak sekilde hucreler
        def quad(a, b, c, d): 
            vs = [bm.verts.new(tuple(v)) for v in (a, b, c, d)]; bm.faces.new(vs)
        def box(lo, hi, skip):
            """lo..hi kutusunun yuzleri; skip: komsu hucreyle birlesen yuzler (eksen, isaret)"""
            for ax in range(3):
                for sg in (-1, 1):
                    if (ax, sg) in skip: continue
                    e1, e2 = [(1, 2), (2, 0), (0, 1)][ax]; c = np.zeros((4, 3)); c[:, ax] = hi[ax] if sg > 0 else lo[ax]; q = [(lo[e1], lo[e2]), (hi[e1], lo[e2]), (hi[e1], hi[e2]), (lo[e1], hi[e2])]; q = q if sg > 0 else q[::-1]
                    for i, (u, v) in enumerate(q): c[i, e1], c[i, e2] = u, v
                    quad(*c)
        for k in range(4):                                                # k: 0 yarim, 1, 2, 3 tam/yarim
            ax = k % 3; nx = (k + 1) % 3; pv = (k + 2) % 3; e = np.zeros(3); e[ax] = 1
            lo = off - H_; hi = off + H_; lo, hi = lo.copy(), hi.copy(); a0, a1 = (N / 2 if k == 0 else H_), (N - H_ if k < 3 else N / 2)
            lo[ax], hi[ax] = off[ax] + a0, off[ax] + a1; sk = {(ax, 1), (ax, -1)}; box(lo, hi, sk)        # kiris govdesi (uclari acik)
            off = off + e * N
            if k < 3: box(off - H_, off + H_, {(ax, -1), (nx, 1)})            # kose kupu
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); me = bpy.data.meshes.new('beam'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('beam', me); bpy.context.scene.collection.objects.link(o); o.location = back; me.materials.append(s.fm)
        b = o.modifiers.new('b', 'BEVEL'); b.width = .032; b.segments = 3; b.limit_method = 'ANGLE'; b.angle_limit = .6; b.harden_normals = False; me.shade_smooth(); wn = o.modifiers.new('w', 'WEIGHTED_NORMAL'); wn.keep_sharp = False; wn.weight = 100; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; s.beam = o
    def shadow_mat(s):
        m, g = material('shad'); v, e = g.attr('v', 'Fac'), g.attr('t', 'Fac'); g.out(g.mixsh(g.transp(), g.emit((.075, .025, .10), 1.), (1 - v.abs()).clamp() ** 1.5 * .72 * e)); s.sm = m
    def shadow(s):
        X = np.zeros((420, 13)); s.sh = grid('shad', X, X, X, s.sm, dict(v=np.broadcast_to(np.linspace(-1, 1, 13), (420, 13)), t=np.broadcast_to((ss(0, .03, np.linspace(0, 1, 420)) * (1 - ss(.93, 1, np.linspace(0, 1, 420))))[:, None], (420, 13)))); s.sh.visible_shadow = s.sh.visible_diffuse = s.sh.visible_glossy = False
    def decor(s):
        """Her biri baska bir 'yukari'ya gore dikilmis kucuk mimari: kuleler, merdivenler, kapilar, agaclar."""
        fm2 = flat('flat2', ((.62, .17, .22), (.10, .10, .25), (.95, .70, .50))); dk, g = material('door'); g.out(g.emit((.035, .02, .075), 1.)); gd, g = material('gold'); g.out(g.emit(g.mix((.90, .36, .06), (1., .70, .25), g.normal().xyz()[2].ss(-.2, .9)), 1.)); tr, g = material('tree'); n = g.normal(); g.out(g.emit(g.mix((.03, .11, .12), (.16, .42, .30), g.dot(n, (.2, .45, .87)).ss(-.3, .9)), 1.))
        def obj(kind, **k): getattr(bpy.ops.mesh, 'primitive_' + kind + '_add')(**k); return bpy.context.object
        def place(o, base, up, m, z, off=(0, 0)):
            R_ = {0: Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))), 1: Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))), 2: Matrix.Identity(3)}[up].to_4x4(); o.matrix_world = Matrix.Translation(Vector(base)) @ R_ @ Matrix.Translation((off[0], off[1], z)) @ o.matrix_basis.copy(); o.data.materials.append(m); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
        def tower(base, up, h=1.1, r=.20):
            o = obj('cube', size=1); o.scale = (r * 2, r * 2, h); place(o, base, up, fm2, h / 2); o = obj('cube', size=1); o.scale = (r * 2.6, r * 2.6, .09); place(o, base, up, fm2, h); o = obj('uv_sphere', segments=32, ring_count=20, radius=r * .98); o.data.shade_smooth(); o.scale = (1, 1, 1.25); place(o, base, up, gd, h + .16); o = obj('cone', vertices=16, radius1=.022, depth=.34); place(o, base, up, gd, h + .52)
            for sd in ((r + .002, 0), (0, r + .002)):
                o = obj('cube', size=1); o.scale = (.004 if sd[0] else r * .62, .004 if sd[1] else r * .62, .30); place(o, base, up, dk, h * .58, sd); 
        def stairs(base, up, n=6, w=.55):
            for i in range(n): o = obj('cube', size=1); o.scale = (.17, w, .17 * (i + 1)); place(o, base, up, fm2, .085 * (i + 1), (-.17 * i, 0))
        def tree(base, up, h=.7): o = obj('cylinder', vertices=12, radius=.022, depth=.3); place(o, base, up, dk, .10); o = obj('uv_sphere', segments=24, ring_count=16, radius=.5); o.data.shade_smooth(); o.scale = (.24, .24, h); place(o, base, up, tr, h * .5 + .17)
        B = -ISO * 26; T = lambda *a: np.array(a, float) + B
        tower(T(N + .0, -.02, H_), 2, .95); tree(T(.75, -.30, H_), 2, .55); tree(T(1.12, -.34, H_), 2, .8); tower(T(N + H_, N, -.02), 0, .95); tree(T(N + H_, .85, -.32), 0, .7); tower(T(-.02, H_, 0), 1, .95); tree(T(N - .30, N + H_, .9), 1, .75); tree(T(N - .34, N + H_, 1.3), 1, .5)
        # yuzen adalar
        r = np.random.default_rng(6); S = []; e1 = unit(np.array([-1., 1, 0])); e2 = np.cross(ISO, e1)
        for a, b, sz, up in ((-4.75, 1.75, 1.10, 2), (4.65, 1.55, .95, 0), (-4.9, -1.9, .80, 1), (4.75, -1.75, 1.12, 2), (-6.6, .2, .8, 0), (6.9, .3, .9, 1), (2.9, 3.6, .5, 1), (-2.6, 3.9, .55, 0), (0.6, -4.3, .7, 2)):
            c = s.c0 + e1 * a + e2 * b - ISO * 40; o = obj('cube', size=sz); bv = o.modifiers.new('b', 'BEVEL'); bv.width = .05; bv.segments = 3; o.data.materials.append(s.fm); o.location = c; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; u_ = np.eye(3)[up]; base = c + u_ * sz / 2; S.append(o)
            if sz > .9: tower(base + np.roll([0, 0, 0], 0), up, .8 * sz, .15)
            else: tree(base, up, .6)
            if sz > 1.05: stairs(base + np.eye(3)[(up + 1) % 3] * sz * .30, up, 3, .22)
    def fr(s, t): return frames(s.path, s.u0 + 1.30 * t, neck=(1., 2.8), stab=.6)
    def tongue(s, t): return s.flick(t, [.9, 1.6, 2.3])
    def apply(s, t):
        uu = s.u0 + 1.30 * t - np.linspace(.12, L - .35, 420); p = s.path.pos(uu); u = s.path.up(uu); tg = unit(np.gradient(p, axis=0)); b = np.cross(u, tg); w = (body_r(np.linspace(.12, L - .35, 420)) * 1.0 + .085)[:, None, None]; X = p[:, None] + b[:, None] * np.linspace(-1, 1, 13)[None, :, None] * w * 1.45 + u[:, None] * .004 - np.array([.0, .0, .0])
        X = X + (np.array([0, .03, -.05]))[None, None]; s.sh.data.attributes['position'].data.foreach_set('vector', X.astype(np.float32).ravel()); s.sh.data.update()
    def ortho_at(s, t):
        z = key(t, [(-1, 2.2), (0, 6.4), (1.5, 11.6), (4, 11.2)]); u = float(np.clip(1 - (s.dur - t) / s.dive, 0, 1)); return float(np.exp(np.log(z) * (1 - u ** 1.45) + np.log(.046) * u ** 1.45))
    def cam(s, t):
        hd = at(s.fr(t), .35); hp = hd - ISO * (ISO @ hd); w = key(t, [(-1, .75), (0, .55), (1.4, .0), (4, .0)]); T = s.c0 * (1 - w) + hp * w; ro = key(t, [(-1, -.50), (0, -.36), (4, .34)]); up = unit(np.array([0, 0, 1.]) - ISO * ISO[2]); up = rot(up, ISO, np.array(ro)); T = T + up * .10; return T + ISO * 60, T, up, 50., 60., 8.
    def _dive(s, t, k, tin):
        c = s.cam(t); u = float(np.clip(1 - (tin - t) / s.dive, 0, 1))
        if u <= 0: return c
        fr = s.fr(t); p, n = s.scale_at(fr, k); i = s.sn.info; ax = unit(at(fr, i['s0'][k] - .1) - at(fr, i['s0'][k] + .1)); pos, tgt, up = c[:3]; w = float(ss(0, .5, u)); q = p - ISO * (ISO @ p) ; T = tgt * (1 - w) + q * w; w2 = float(ss(.35, 1, u)); d = slerp(ISO, n, w2); pp = T + ISO * (ISO @ p) * 1.0; upd = unit(np.cross(ax, -n)); upd = upd if upd @ up > 0 else -upd; U = slerp(up, upd, w2); wd = float(ss(0, .3, u)); D = (60 * (1 - wd) + 6 * wd) * (1 - w2) + 1.0 * w2; return pp + d * D, pp, U, 50., D, 8.
