"""Palmetto malzemeleri (gercekci takim)."""
import bpy, numpy as np
from nodes import material, V
OR, RU, GB, DK = (.74, .072, .006), (.36, .035, .010), (.27, .205, .175), (.085, .036, .024)
WHITE, PINK = (.80, .745, .752), (.78, .60, .60)

def np_image(name, arr):
    h, w = arr.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    a = np.ones((h, w, 4), np.float32); a[..., :3] = arr; im.pixels.foreach_set(a.ravel()); im.pack() if False else None; im.update(); return im

def fleck_nodes(g):
    """(renk, maske): maske yalniz benekli pullarda; iki tonlu benekler pul boyunca gecisli."""
    x, v, kind = g.attr('suv').xyz(); r1, r2, r3 = g.attr('srnd').xyz(); t, k, j = g.attr('fleck').xyz()
    p = g.vec(x * 3 + k * 7.13, v * 4 + j * 3.77, r1 * 9)
    n = g.noise(p, 1.6, 4, .6); n2 = g.noise(p, 7., 3, .6)
    is1, is2, is3 = (t - 1).abs().lt(.3), (t - 2).abs().lt(.3), (t - 3).abs().lt(.3)
    edge = x * (r2 * 1.6 - .8) + v * (r3 * 1.6 - .8) + (n - .5) * 1.5 + (n2 - .5) * .35      # kismi kaplama
    part = edge.ss(-.62, -.50)                                                # cogu pul neredeyse tam dolu
    two = (x + (n - .5) * 1.5 + (n2 - .5) * .4 - (r2 - .5) * .7).ss(.02, .22)
    c1 = g.mix(OR, RU, ((r1 - .55) * 2.2).clamp() * .8 + (n2 - .5) * .4)
    c2 = g.mix(GB, g.mix(OR, RU, r3), two)
    c3 = g.mix(DK, GB, two)
    col = g.mix(g.mix(c1, c2, is2), c3, is3)
    mask = t.gt(.5) * (part * is1 + is2 * edge.ss(-.95, -.8) + is3 * edge.ss(-.95, -.8))
    return col, mask, (x, v, kind, r1, r2, r3, t)

def body(name='body', white=WHITE, sss=.22, rough=.36, film=330., emis=None):
    m, g = material(name); col, mask, (x, v, kind, r1, r2, r3, t) = fleck_nodes(g)
    P = g.coord('Object')
    base = g.mix(white, (white[0] * .95, white[1] * .885, white[2] * .915), r1 * .8)
    tip = (x.ss(.30, .74) * .35 + v.abs().ss(.55, 1.05) * .22) * (1 - kind)
    base = g.mix(base, (.74, .60, .60), tip)                               # pul kenari hafif pembe
    base = g.mix(base, (.84, .79, .76), kind)                              # karin daha krem
    c = g.mix(base, col, mask)
    st = (v * 46 + g.noise(g.vec(x * 2, v * 6, r1 * 20), 3., 2) * 5).sin() * .5 + .5
    h = st * .10 + g.noise(g.vec(x * 6, v * 6, r1 * 30), 4., 3) * .5
    nb = g.bump(h, .10, .003)
    ro = rough + (g.noise(P, 9., 3) - .5) * .16
    b = g.principled(Base_Color=c, Roughness=ro, Normal=nb, Subsurface_Weight=sss, Subsurface_Radius=(1., .38, .28), Subsurface_Scale=.018,
                     Specular_IOR_Level=.5, Coat_Weight=.18, Coat_Roughness=.18, Thin_Film_Thickness=film, Thin_Film_IOR=1.36)
    if emis: 
        n = b.o.node; g.nt.links.new(g.mix((0, 0, 0), emis[0], mask).o, n.inputs['Emission Color']); n.inputs['Emission Strength'].default_value = emis[1]
    g.out(b); return m

def skin(col=(.52, .36, .36)):
    m, g = material('skin'); g.out(g.principled(Base_Color=col, Roughness=.6, Subsurface_Weight=.3, Subsurface_Radius=(1., .4, .3), Subsurface_Scale=.015)); return m

def headm(sn, sss=.25):
    arr = sn.headcol; D = np.minimum(sn.headD['D'], sn.headD['DM']); hh = 1 - np.exp(-(D / .0012) ** 1.6) + .25 * (1 - np.exp(-D / .012)); hh = np.concatenate([hh[:, ::-1], hh], 1)
    m, g = material('headm'); im = np_image('headcol', arr); im2 = np_image('headh', np.repeat(hh[..., None], 3, 2)); u, v, d = g.attr('huv').xyz()
    t = g.raw('ShaderNodeTexImage', {'Vector': g.vec(v, u, 0)}); t.image = im; t.extension = 'EXTEND'; t.interpolation = 'Cubic'
    t2 = g.raw('ShaderNodeTexImage', {'Vector': g.vec(v, u, 0)}); t2.image = im2; t2.extension = 'EXTEND'; t2.interpolation = 'Cubic'
    h = g.noise(g.vec(u * 60, v * 90, 0), 1., 4, .6)
    b = g.principled(Base_Color=t.outputs[0], Roughness=.34 + (h - .5) * .2, Normal=g.bump(h, .08, .003, g.bump(V(g.nt, t2.outputs[0]), .55, .0022)), Subsurface_Weight=sss, Subsurface_Radius=(1., .4, .3),
                     Subsurface_Scale=.018, Coat_Weight=.15, Coat_Roughness=.2, Thin_Film_Thickness=330., Thin_Film_IOR=1.36)
    g.out(b); return m

def eye(emis=0.):
    """Gumus gri iris, bordo-siyah yuvarlak bebek, koyu dis halka."""
    m, g = material('eye'); T, H, _ = g.attr('euv').xyz(); r = T
    fib = g.noise(g.vec(H.cos() * 9, H.sin() * 9, T * 2.2), 2.2, 4, .65); sp = g.noise(g.vec(H.cos() * T * 30, H.sin() * T * 30, 1), 1.6, 3, .7)
    iris = g.mix((.70, .61, .58), (.15, .135, .135), (fib - .34) * 2.2); iris = g.mix(iris, (.055, .06, .055), sp.ss(.50, .68) * .85)
    iris = g.mix((.66, .68, .63), iris, r.ss(.41, .50)); iris = g.mix(iris, (.045, .05, .05), r.ss(.66, .96) * .92)
    c = g.mix((.018, .003, .004), iris, r.ss(.385, .425)); c = g.mix(c, (.012, .010, .011), r.ss(.94, 1.04))
    b = g.principled(Base_Color=c, Roughness=.30, Metallic=r.ss(.42, .48) * .35, Specular_IOR_Level=.3, Coat_Weight=1., Coat_Roughness=.015, Coat_IOR=1.45, Emission_Color=c, Emission_Strength=emis)
    g.out(b); return m

def tongue():
    m, g = material('tongue'); g.out(g.principled(Base_Color=(.30, .028, .035), Roughness=.28, Subsurface_Weight=.3, Subsurface_Radius=(1., .2, .15), Subsurface_Scale=.01, Coat_Weight=.6, Coat_Roughness=.1)); return m

def realistic(sn, **k): sn.setmat(body(**k), skin(), headm(sn), eye(), tongue())
