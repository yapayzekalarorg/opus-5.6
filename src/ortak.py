"""Sahne kurulumu, kamera, ışık, ağ yardımcıları, EXR çıktı."""
import bpy, numpy as np, os, time, sys
from mathutils import Matrix, Vector
FPS = 30
def kur(res=(1920, 1080), pct=100, spp=64, thr=.02, bounces=(6, 3, 3, 4), aov=('filiz', 'parilti')):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'GPU'; c.samples = spp; c.adaptive_threshold = thr; c.use_denoising = True; c.denoising_use_gpu = True; c.denoising_quality = 'HIGH'; c.denoising_prefilter = 'ACCURATE'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = bounces; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6; c.sample_clamp_direct = 0; c.blur_glossy = .5
    r = s.render; r.resolution_x, r.resolution_y = res; r.resolution_percentage = pct; r.fps = FPS; r.use_persistent_data = True; s.view_settings.view_transform = 'Raw' if False else 'Standard'; r.use_motion_blur = True; r.motion_blur_shutter = .5
    im = r.image_settings
    try: im.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'DWAA'; vl = s.view_layers[0]; vl.use_pass_combined = True; vl.use_pass_z = True
    for a in aov: n = vl.aovs.add(); n.name = a; n.type = 'VALUE'
    cam = bpy.data.cameras.new('C'); o = bpy.data.objects.new('C', cam); s.collection.objects.link(o); s.camera = o; cam.clip_start = .005; cam.clip_end = 2000; o.rotation_mode = 'QUATERNION'; return s, o
def look(o, pos, target, up=(0, 0, 1), roll=0.):
    p, t = Vector(pos), Vector(target); f = (t - p).normalized(); u = Vector(up); r = f.cross(u).normalized(); u = r.cross(f); m = Matrix((r, u, -f)).transposed() @ Matrix.Rotation(roll, 3, 'Z'); o.matrix_world = Matrix.Translation(p) @ m.to_4x4()
def isik(kind, pos, target=(0, 0, 0), energy=100, size=1., col=(1, 1, 1), spread=None, name='L', size_y=None):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = col; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o)
    if kind == 'AREA': l.shape = 'RECTANGLE' if size_y else 'DISK'; l.size = size; l.size_y = size_y or size
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    if spread: l.spread = spread
    look(o, pos, target, (0, .01, 1)); return o
def ag(name, Vt, F, mat=None, smooth=True, attrs=None):
    Vt = np.asarray(Vt, np.float32); F = np.asarray(F, np.int32); m = F.shape[1]; me = bpy.data.meshes.new(name); me.vertices.add(len(Vt)); me.loops.add(F.size); me.polygons.add(len(F)); me.vertices.foreach_set('co', Vt.ravel()); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, F.size, m, dtype=np.int32)); me.update(calc_edges=True)
    if smooth: me.shade_smooth()
    for k, v in (attrs or {}).items(): v = np.asarray(v, np.float32); me.attributes.new(k, 'FLOAT' if v.ndim == 1 else 'FLOAT_VECTOR', 'POINT').data.foreach_set('value' if v.ndim == 1 else 'vector', v.ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def izgara(name, X, Y, Z, mat=None, attrs=None):
    n, m = X.shape; i = np.arange(n * m).reshape(n, m); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); return ag(name, np.stack([X, Y, Z], -1).reshape(-1, 3), F, mat, True, {k: np.asarray(v).reshape(-1) if np.asarray(v).ndim == 2 else np.asarray(v).reshape(-1, 3) for k, v in (attrs or {}).items()})
def donel(name, prof, n=96, mat=None, attrs=None):
    """prof: [(r,z)...] dönel yüzey"""
    p = np.asarray(prof, float); a = np.linspace(0, 2 * np.pi, n + 1); return izgara(name, np.outer(np.cos(a), p[:, 0]), np.outer(np.sin(a), p[:, 0]), np.outer(np.ones(n + 1), p[:, 1]), mat, attrs)
def boru(name, P, r, n=12, mat=None, attrs=None, kapali=False, ag_=True):
    """Eğri boyunca boru: P (m,3), r sayı ya da (m,)"""
    P = np.asarray(P, float); m = len(P); T = np.gradient(P, axis=0) if not kapali else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; N = np.zeros_like(P); a = np.eye(3)[np.argmin(abs(T[0]))]; N[0] = np.cross(T[0], a); N[0] /= np.linalg.norm(N[0])
    for i in range(1, m): q = N[i - 1] - T[i] * (N[i - 1] @ T[i]); N[i] = q / (np.linalg.norm(q) + 1e-12)
    B = np.cross(T, N); r = np.broadcast_to(np.asarray(r, float), (m,)); a = np.linspace(0, 2 * np.pi, n, endpoint=False); Vt = (P[:, None] + (N[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]) * r[:, None, None]).reshape(-1, 3); i = np.arange(m * n).reshape(m, n); j = np.roll(i, -1, 1); F = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)
    if kapali: F = np.concatenate([F, np.stack([i[-1], j[-1], j[0], i[0]], -1)])
    if not ag_: return Vt, F
    return ag(name, Vt, F, mat, True, attrs)
def cek(path):
    s = bpy.context.scene; s.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
