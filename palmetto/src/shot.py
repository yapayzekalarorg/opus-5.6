"""Cekim cercevesi: zaman cizelgesi, kamera anahtarlari, pula dalis, maske verisi, render dongusu."""
import bpy, numpy as np, json, os, time
from common import *
from snake import *
from shape import *
SHOTS = dict(home=(0, 120), cosmos=(120, 240), voxel=(240, 360), ink=(360, 480), abyss=(480, 600), penrose=(600, 720), montage=(720, 780), final=(780, 900))
PRE, POST = 20, 20            # komsu evrenle ust uste binen kareler
CLOSE = .062                  # pulun ekrani tamamen doldurdugu kamera uzakligi

def key(t, ks):
    """ks: [(t, deger|dizi)...] puruzsuz ara deger."""
    tk = [k[0] for k in ks]; vs = np.array([np.atleast_1d(np.asarray(k[1], float)) for k in ks])
    r = np.array([pchip(tk, vs[:, i], np.array([float(t)]))[0] for i in range(vs.shape[1])]); return r if len(r) > 1 else float(r[0])

def basis(fr, s, w=.8):
    """s civarinda ortalanmis govde cercevesi: (merkez, ileri, sol, yukari)"""
    m = np.abs(SG - s) < w; C, B, U = fr; c = np.array([np.interp(s, SG, C[:, k]) for k in range(3)])
    f = unit(C[m][0] - C[m][-1]); u = unit(U[m].mean(0)); b = unit(np.cross(u, f)); return c, f, b, np.cross(f, b)

def rel(fr, s, off, w=.8):
    c, f, b, u = basis(fr, s, w); return c + f * off[0] + b * off[1] + u * off[2]

def slerp(a, b, t):
    a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float)); d = np.clip(a @ b, -1, 1); o = np.arccos(d)
    return a if o < 1e-4 else unit((np.sin((1 - t) * o) * a + np.sin(t * o) * b) / np.sin(o))

def izin():
    """render_guvenli.py ile haberlesme: BEKLE dosyasi varken bekler, DUR varsa False."""
    k = os.environ.get('PALMETTO_KONTROL')
    if not k: return True
    while os.path.exists(k + '/BEKLE') and not os.path.exists(k + '/DUR'): time.sleep(2)
    return not os.path.exists(k + '/DUR')

class Shot:
    name = ''; portal_in = None; portal_out = None; cuts = (); force = None; dive = .85; size = 1.0; divelens = 50.; ortho = False; closek = 1.0
    def __init__(s, res, pct, spp):
        a, b = SHOTS[s.name]; s.f0, s.f1 = a, b; s.dur = (b - a) / FPS; s.res = res; s.setup(res, pct, spp)
    def fr(s, t): raise NotImplementedError
    def cam(s, t): raise NotImplementedError       # (pos, target, up, lens, focus, fstop)
    def apply(s, t): pass
    def tongue(s, t): return 0, 0, 0
    def flick(s, t, times, d=.42, amp=1.):
        for a in times:
            if a <= t < a + d:
                u = (t - a) / d; e = min(1, np.sin(np.pi * u) * 1.7); return e * amp, .55 * np.sin(u * 2 * np.pi * 2.6), .10
        return 0, 0, 0
    # --- pul secimi
    def pick(s, sv, q):
        i = s.sn.info; d = ((i['s0'] - sv) / .07) ** 2 + ((i['q0'] - q) / i['dq']) ** 2; k = int(np.argmin(d)); a = s.sn.scales.data.attributes['fleck']
        n = i['nu'] * i['nv']; v = np.empty(len(a.data) * 3, np.float32); a.data.foreach_get('vector', v); v = v.reshape(-1, 3); v[k * n:(k + 1) * n, 0] = 1
        a.data.foreach_set('vector', v.ravel()); return k
    def scale_at(s, fr, k): i = s.sn.info; return scale_frame(fr, i['s0'][k] + .012, i['q0'][k])
    def _dive(s, t, k, tin):
        """k penceresine dalis; tin: dalisin bittigi an. Geri cikista zaman ters."""
        c = s.cam(t); u = np.clip(1 - (tin - t) / s.dive, 0, 1) if tin > 0 else np.clip(1 - (t - tin) / s.dive, 0, 1)
        if u <= 0: return c
        fr = s.fr(t); p, n = s.scale_at(fr, k); pos, tgt, up, lens, foc, fst = c; pos, tgt, up = map(lambda a: np.asarray(a, float), (pos, tgt, up))
        i = s.sn.info; ax = unit(at(fr, i['s0'][k] - .15) - at(fr, i['s0'][k] + .15))
        d0 = np.linalg.norm(pos - p); w = float(ss(0, 1, u ** .9)); d = np.exp(np.log(d0) * (1 - u ** 1.55) + np.log(CLOSE * s.size * s.closek) * u ** 1.55)
        dr = slerp(pos - p, n, float(ss(.05, .9, u))); P = p + dr * d
        T = tgt + (p - tgt) * float(ss(0, .55, u)); f = unit(T - P); upd = unit(np.cross(ax, -n)); upd = upd if upd @ up > 0 else -upd
        U = slerp(up, upd, w); foc = np.exp(np.log(foc) * (1 - w) + np.log(max(np.linalg.norm(p - P), 1e-3)) * w)
        return P, T, U, lens + (s.divelens - lens) * w, foc, fst + (max(fst, 22) - fst) * w
    def camera(s, t):
        if s.portal_out is not None and t > s.dur - s.dive: return s._dive(t, s.portal_out, s.dur)
        if s.portal_in is not None and t < s.dive: return s._dive(t, s.portal_in, 0.)
        return s.cam(t)
    def key_camera(s, frames):
        o, cd = s.cam_o, s.cam_o.data; o.rotation_mode = 'QUATERNION'; q0 = None
        keys = [(f, None) for f in range(min(frames) - 2, max(frames) + 3)]
        for i, c in enumerate(s.cuts):                                # sert kesme: ortucu iki dunyayi karistirmasin
            if min(frames) - 1 < s.f0 + c < max(frames) + 2: keys += [(s.f0 + c - .51, i), (s.f0 + c - .49, i + 1)]
        for f, s.force in sorted(keys, key=lambda k: k[0]):
            pos, tgt, up, lens, foc, fst = s.camera((f - s.f0) / FPS); look(o, pos, tgt, up); q = o.matrix_world.to_quaternion()
            if q0 is not None and q0.dot(q) < 0: q.negate()
            q0 = q.copy(); o.location = pos; o.rotation_quaternion = q; cd.lens = lens
            if s.ortho: cd.ortho_scale = s.ortho_at((f - s.f0) / FPS)
            cd.dof.focus_distance = foc; cd.dof.aperture_fstop = fst
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f); cd.keyframe_insert('lens', frame=f)
            cd.keyframe_insert('dof.focus_distance', frame=f); cd.keyframe_insert('dof.aperture_fstop', frame=f)
            if s.ortho: cd.keyframe_insert('ortho_scale', frame=f)
        s.force = None
        for I in (o, cd):                                             # dogrusal: uc anahtarlardaki yumusatma bulanikligi bozuyordu
            ac = I.animation_data.action
            for L_ in ac.layers:
                for st in L_.strips:
                    for cb in st.channelbags:
                        for fc in cb.fcurves:
                            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    # --- pul cokgenleri ekran koordinatinda (birlestirme icin)
    def outline(s, k, fr):
        i = s.sn.info; n = i['nu'] * i['nv']; g = np.arange(n).reshape(i['nu'], i['nv']); lo = np.concatenate([g[:, 0], g[-1, 1:], g[::-1, -1][1:], g[0, ::-1][1:-1]])
        if not hasattr(s, '_sc'): s._sc = s.sn.idx[s.sn.scales.name]
        a, u, y, z = s._sc; j = lo + k * n; C, B, U = fr; h = lambda A: A[a[j]] * (1 - u[j]) + A[a[j] + 1] * u[j]
        return h(C) + y[j] * h(B) + z[j] * h(U)
    def project(s, P):
        from bpy_extras.object_utils import world_to_camera_view as w
        sc = bpy.context.scene; return [[(v := w(sc, s.cam_o, Vector(p))).x * s.res[0], (1 - v.y) * s.res[1], v.z] for p in P]
    def neighbours(s, k):
        i = s.sn.info; ds = i['s0'][k] - i['s0']; dq = np.abs(i['q0'] - i['q0'][k]) / i['dq']; a = i['a'][k]
        return np.where((ds > .25 * a) & (ds < 1.3 * a) & (dq < 1.6))[0]
    def portal_json(s, t, k):
        fr = s.fr(t); return dict(own=s.project(s.outline(k, fr)), nb=[s.project(s.outline(int(j), fr)) for j in s.neighbours(k)])
    def pose(s, t, blur=True):
        s.sn.set_tongue(*s.tongue(t)); s.sn.pose(s.fr(t), (s.fr(t + .25 / FPS), s.fr(t - .25 / FPS)) if blur else None)
    def extra_json(s, t): return {}
    def run(s, frames, out, blur=True, skip=True):
        sc = bpy.context.scene; os.makedirs(out, exist_ok=True); s.key_camera(frames); sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .5; T = time.time(); n = 0
        for f in frames:
            fn = f'{out}/{f - s.f0 + 100:04d}.png'
            if skip and os.path.exists(fn): continue
            if not izin(): print('DUR isareti: parca erken bitti', flush=True); break
            t = (f - s.f0) / FPS; sc.frame_set(f); s.pose(t, blur); s.apply(t); bpy.context.view_layer.update()
            J = {}
            if s.portal_out is not None and t > s.dur - s.dive - .3: J['out'] = s.portal_json(t, s.portal_out)
            if s.portal_in is not None and t < s.dive + .3: J['in'] = s.portal_json(t, s.portal_in)
            J.update(s.extra_json(t)); yk = fn[:-4] + '_tmp.json'
            with open(yk, 'w') as h: json.dump(J, h); h.flush(); os.fsync(h.fileno())
            os.replace(yk, fn[:-4] + '.json'); dt = render(fn[:-4] + '_tmp.png')
            with open(fn[:-4] + '_tmp.png', 'r+b') as h: os.fsync(h.fileno())                # elektrik kesilse de yarim dosya kalmasin
            os.replace(fn[:-4] + '_tmp.png', fn); n += 1; print(f'{s.name} {f - s.f0:4d} {dt:5.1f}s', flush=True)
        print(f'BITTI {s.name} {n} kare {time.time() - T:.0f}s', flush=True)

# ---------------- ortam yardimcilari
def vnoise(x, y, seed=0, z=0.):
    """2B deger gurultusu, kubik."""
    r = np.random.default_rng(seed); G_ = r.random((256, 256)); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - xi, y - yi; u, v = u*u*u*(u*(u*6-15)+10), v*v*v*(v*(v*6-15)+10)
    g = lambda a, b: G_[a % 256, b % 256]; return (g(xi, yi)*(1-u)+g(xi+1, yi)*u)*(1-v) + (g(xi, yi+1)*(1-u)+g(xi+1, yi+1)*u)*v
def fbm2(x, y, seed=0, o=4, gain=.5):
    s, a, t = 0, 1, 0
    for k in range(o): s = s + a * vnoise(x * 2**k + 17.3*k, y * 2**k + 5.1*k, seed + k); t += a; a *= gain
    return s / t

def scatter(name, P, R, S, objs, pick=None, seed=0):
    """Geometry Nodes ile ornekleme: P konum, R euler, S olcek; objs koleksiyondan rastgele secilir."""
    col = bpy.data.collections.new(name + '_src')
    for i, o in enumerate(objs):
        for c in list(o.users_collection): c.objects.unlink(o)
        o.name = f'{name}_{i:03d}'; col.objects.link(o)
    me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel())
    me.attributes.new('rot', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.asarray(R, np.float32).ravel())
    S = np.asarray(S, np.float32); S = np.repeat(S[:, None], 3, 1) if S.ndim == 1 else S
    me.attributes.new('scl', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', S.ravel())
    pk = np.random.default_rng(seed).integers(0, len(objs), len(P)) if pick is None else pick
    me.attributes.new('pk', 'INT', 'POINT').data.foreach_set('value', np.asarray(pk, np.int32))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree'); ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, Lk = ng.nodes, ng.links; gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); mp = N.new('GeometryNodeMeshToPoints'); ip = N.new('GeometryNodeInstanceOnPoints'); ci = N.new('GeometryNodeCollectionInfo')
    ci.inputs[0].default_value = col; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    def na(n, t): a = N.new('GeometryNodeInputNamedAttribute'); a.data_type = t; a.inputs[0].default_value = n; return a.outputs[0]
    e = N.new('FunctionNodeEulerToRotation'); Lk.new(na('rot', 'FLOAT_VECTOR'), e.inputs[0])
    Lk.new(gi.outputs[0], mp.inputs[0]); Lk.new(mp.outputs[0], ip.inputs['Points']); Lk.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True
    Lk.new(na('pk', 'INT'), ip.inputs['Instance Index']); Lk.new(e.outputs[0], ip.inputs['Rotation']); Lk.new(na('scl', 'FLOAT_VECTOR'), ip.inputs['Scale']); Lk.new(ip.outputs[0], go.inputs[0])
    m = o.modifiers.new('gn', 'NODES'); m.node_group = ng; return o
