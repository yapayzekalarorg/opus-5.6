import bpy, numpy as np, os, time, sys
from mathutils import Matrix, Vector
FPS = 30
def reset(res=(1920, 1080), pct=100, spp=64, thr=.02, look='AgX - Medium High Contrast', view='AgX', bounces=(6, 3, 3, 4)):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'GPU'; c.samples = spp; c.adaptive_threshold = thr; c.use_denoising = True
    c.denoising_use_gpu = True; c.denoising_quality = 'HIGH'; c.denoising_prefilter = 'ACCURATE'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = bounces; c.transparent_max_bounces = 12
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6; c.sample_clamp_direct = 0
    s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = pct; s.render.fps = FPS
    s.view_settings.view_transform = view
    if look:
        try: s.view_settings.look = look
        except Exception as e: print('look', e)
    s.render.use_persistent_data = True; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.compression = 15; s.render.image_settings.color_depth = '16' if pct == 100 else '8'
    cam = bpy.data.cameras.new('C'); o = bpy.data.objects.new('C', cam); s.collection.objects.link(o); s.camera = o; cam.clip_start = .005; cam.clip_end = 2000
    return s, o
def look(o, pos, target, up=(0, 0, 1), roll=0.):
    p, t = Vector(pos), Vector(target); f = (t - p).normalized(); u = Vector(up); r = f.cross(u).normalized(); u = r.cross(f)
    m = Matrix((r, u, -f)).transposed(); m = m @ Matrix.Rotation(roll, 3, 'Z'); o.matrix_world = Matrix.Translation(p) @ m.to_4x4()
def light(kind, pos, target=(0, 0, 0), energy=100, size=1., col=(1, 1, 1), spread=None, name='L'):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = col; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o)
    if kind == 'AREA': l.shape = 'DISK'; l.size = size
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    if spread: l.spread = spread
    look(o, pos, target, (0, .01, 1)); return o
def mesh(name, V, F, mat=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in F]); me.update()
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def grid(name, X, Y, Z, mat=None, attrs=None):
    n, m = X.shape; i = np.arange(n * m).reshape(n, m); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).astype(np.int32)
    me = bpy.data.meshes.new(name); me.vertices.add(n * m); me.loops.add(F.size); me.polygons.add(len(F))
    me.vertices.foreach_set('co', np.stack([X, Y, Z], -1).astype(np.float32).ravel()); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32))
    me.update(calc_edges=True); me.shade_smooth(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for k, v in (attrs or {}).items(): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(v, np.float32).ravel())
    if mat: me.materials.append(mat)
    return o
def render(path):
    s = bpy.context.scene; s.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
