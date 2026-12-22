"""Tek zaman çizelgesi. Kare numarası -> Filiz'in duruşu, tohumun yeri, yüz ifadesi. Evrenler yalnız dekordur."""
import json, os, numpy as np
Z = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zaman.json'), encoding='utf8')); O = Z['olay']; H = Z['hapsu']; FPS = 30
def cl(x): return np.clip(x, 0, 1)
def ss(a, b, x): u = cl((x - a) / (b - a)); return u * u * (3 - 2 * u)
def us(a, b, x): u = cl((x - a) / (b - a)); return u * u * u * (u * (u * 6 - 15) + 10)
def yav(a, b, x): return 1 - (1 - cl((x - a) / (b - a))) ** 3
def hiz(a, b, x): return cl((x - a) / (b - a)) ** 2
def son(u, f, c): return 0. if u <= 0 else float(np.exp(-c * u) * np.sin(2 * np.pi * f * u))
def ara(t, L, e=us):
    """L: [(kare, değer, [yumuşatma])]"""
    if t <= L[0][0]: return np.asarray(L[0][1], float)
    for a, b in zip(L, L[1:]):
        if t <= b[0]: k = (b[2] if len(b) > 2 else e)(a[0], b[0], t); return np.asarray(a[1], float) * (1 - k) + np.asarray(b[1], float) * k
    return np.asarray(L[-1][1], float)
# hapşırık: (kare, ilk nefes, ikinci nefes, güç)
HAP = {120: (90, 105, 1.), 240: (212, 227, 1.), 360: (334, 347, 1.), 480: (466, 473, 1.1), 600: (570, 585, 1.), 630: (616, 623, .75), 645: (636, 640, .6), 660: (651, 655, .6), 690: (668, 677, 1.35), 870: (848, 858, 0.)}
YUZ = [(0, 'normal'), (52, 'sasi'), (90, 'ha1'), (97, 'sasi'), (103, 'ha1'), (107, 'ha2'), (119, 'hapsu'), (134, 'kapali'), (139, 'saskin'), (150, 'bak_asagi'), (163, 'bak_sag'), (184, 'saskin'), (204, 'sasi'), (212, 'ha1'), (219, 'sasi'), (225, 'ha1'), (229, 'ha2'), (239, 'hapsu'),
       (360, 'hapsu'), (376, 'kapali'), (392, 'saskin'), (400, 'normal'), (412, 'kapali'), (416, 'normal'), (436, 'rahat'), (460, 'mutlu'), (463, 'sasi'), (467, 'ha1'), (473, 'ha2'), (479, 'hapsu'), (497, 'kapali'), (600, 'hapsu'), (608, 'saskin'), (616, 'ha1'), (623, 'ha2'), (629, 'hapsu'), (635, 'ha1'), (640, 'ha2'), (644, 'hapsu'), (650, 'ha1'), (655, 'ha2'), (659, 'hapsu'), (665, 'sasi'), (668, 'ha1'), (674, 'ha2'), (689, 'hapsu'),
       (708, 'kapali'), (714, 'saskin'), (720, 'kapali'), (723, 'rahat'), (736, 'normal'), (740, 'sasi'), (748, 'ha1'), (754, 'ha2'), (762, 'tut'), (786, 'rahat'), (797, 'sefkat'), (811, 'kapali'), (814, 'bak_asagi'), (834, 'sefkat'), (838, 'saskin'), (846, 'bak_asagi'), (856, 'saskin'), (859, 'mutlu'), (866, 'saskin')]
def yuz(k, L=YUZ):
    y = L[0][1]
    for a, b in L:
        if k >= a: y = b
    return y
def hapsu(k, T, n1, n2, g):
    """Bir hapşırığın gövde etkisi. dönüş: eğilme, ezilme, yaprak, bıyık kalkışı, bıyık çırpıntısı"""
    t = k; ha = ss(n1 - 2, n1 + 7, t) * .45 * (1 - .35 * ss(n1 + 8, n2 - 2, t)) + ss(n2 - 2, n2 + 7, t) * .65; tut = 1 - ss(T - 1.2, T + 1.2, t); ha = ha * tut; u = (k - T) / FPS; tit = np.sin(k * 2.9) * .012 * ss(n2 + 2, T, t) * tut
    e = -.30 * ha + tit; ez = 1 + .075 * ha; ya = -.30 * ha; bk = .34 * ha + tit * 3; cr = 0.
    if u > -.05:
        a = ss(-.05, .035, u); e += a * (.62 * np.exp(-5.2 * max(u, 0)) * np.cos(2 * np.pi * 1.35 * max(u, 0))); ez += a * (-.20 * np.exp(-7 * max(u, 0)) * np.cos(2 * np.pi * 2.6 * max(u, 0))); ya += a * (.85 * np.exp(-3.4 * max(u, 0)) * np.cos(2 * np.pi * 2.0 * max(u, 0) - .5)); bk += a * .62 * np.exp(-3.2 * max(u, 0)) * np.cos(2 * np.pi * 2.3 * max(u, 0)); cr = a * np.exp(-4.2 * max(u, 0)) * np.sin(2 * np.pi * 9 * max(u, 0)) * .20
    return np.array([e, ez - 1, ya, bk, cr]) * g
def toplam(k):
    s = np.zeros(5)
    for T, (a, b, g) in HAP.items():
        if a - 3 <= k <= T + 60 and g: s += hapsu(k, T, a, b, g) * (1 - (ss(T + 34, T + 58, k)))
    return s
G_ = (0, -.3, -1); BURUN = np.array([4., 452., 205.])          # model px: burun = bıyığın ortasının üstü
def yol(k):
    """Kök konumu (x sağ, y yukarı, z öne; boy birimi) ve bakış açısı"""
    x = y = z = 0.; ry = 0.
    if k < 120: ry = .10 * ss(60, 90, k)
    elif k < 240: ry = .10 * (1 - ss(120, 150, k)) + .24 * ss(150, 166, k) * (1 - ss(196, 212, k)); y = .05 * np.sin(np.pi * cl((k - 184) / 9)) * (184 <= k <= 193)
    elif 360 <= k < 480:
        # ebru: boyanın içinden çıkış, kayış, dönüş
        y = ara(k, [(384, -1.35), (394, .16, yav), (401, 0., hiz)]); u = us(401, 446, k); a = -1.05 * 2 * np.pi * u; R = .98 * np.sin(np.pi * u) ** .75
        x = R * np.sin(a + .6); z = R * np.cos(a + .6) * .8; ry = kayma_ry(k)
    return x, y, z, ry
def _ebru_xy(k): u = us(401, 446, k); a = -1.05 * 2 * np.pi * u; R = .98 * np.sin(np.pi * u) ** .75; return R * np.sin(a + .6), R * np.cos(a + .6) * .8
def kayma_ry(k):
    """Kayarken gittiği yöne, izleyiciye doğru yumuşatılmış bakış; sonda iki tam tur."""
    x0, z0 = _ebru_xy(k - .5); x1, z1 = _ebru_xy(k + .5); v = np.hypot(x1 - x0, z1 - z0); yon = np.arctan2(x1 - x0, z1 - z0) if v > 1e-4 else 0.; return float(np.clip(yon, -1.15, 1.15)) * ss(.0, .03, v) * (1 - us(434, 444, k)) + 4 * np.pi * us(438, 463, k)
def poz_(k):
    """filiz.poz() sözlüğü"""
    e, ez, ya, bk, cr = toplam(k); t = k / FPS; kem = {}; p = dict(nefes=t, ez=1 + ez, egx=e, kemik=kem); yy = yuz(k); ks = {}
    kem['yaprak_sol'] = [ya * .8, 0, ya * -.15]; kem['yaprak_sol_uc'] = [ya * .7, 0, 0]; kem['yaprak_sag'] = [ya * .8, 0, ya * .15]; kem['yaprak_sag_uc'] = [ya * .7, 0, 0]; kem['biyik_sol'] = [0, -bk * .25, -bk * .8 - cr]; kem['biyik_sag'] = [0, bk * .25, bk * .8 - cr]
    def ek(ad, *v): kem[ad] = list(np.array(kem.get(ad, (0, 0, 0)), float) + np.array(v, float))
    def kol(yan, hedef, w, kutup=None): p['kol_' + yan] = (hedef, kutup or ((-1 if yan == 'sol' else 1), -.5, -.4), float(w))
    ha = max([0] + [ss(a, b + 6, k) * (1 - ss(T - 1, T + 2, k)) for T, (a, b, g) in HAP.items() if g and a <= k <= T + 3]); pat = max([0] + [np.exp(-3.5 * (k - T) / 30) for T, (a, b, g) in HAP.items() if g and T <= k < T + 40])
    kol_ac = ha * .55 + pat * 1.1; ek('omuz_sol', -pat * .7, 0, -kol_ac); ek('omuz_sag', -pat * .7, 0, kol_ac)
    if k < 120:                                                                                   # konma: bıyık çöker, sonra dikkat kesilir
        u = (k - O['konma']) / 30; ek('biyik_sag', 0, 0, -.13 * son(u, 3.2, 3.)); ek('biyik_sol', 0, 0, .05 * son(u - .05, 3.2, 3.)); p['egz'] = -.05 * ss(56, 74, k) * (1 - ss(108, 118, k))
    elif k < 240:                                                                                 # yün: eline bakar, ipi çeker, bıyığı sökülür
        w = us(140, 152, k) * (1 - us(168, 178, k)); s = .5 + .5 * np.sin((k - 140) * .42); kol('sol', (-120, 330 + 18 * s, 215), w); p['egz'] = .09 * w
        w2 = us(158, 170, k) * (1 - us(200, 208, k)); c = ara(k, [(158, 0), (173, 0), (176, 1, hiz), (180, .82), (186, 1.6, hiz), (194, 1.9)]); kol('sag', (330 + 55 * c, 445 - 90 * c, 150 + 60 * c), w2); p['egz'] += -.10 * us(174, 187, k) * (1 - us(192, 204, k)); u = (k - 186) / 30; ek('yaprak_sol', 0, 0, .3 * son(u, 3, 3.5)); ek('yaprak_sag', 0, 0, -.3 * son(u, 3, 3.5)); ek('biyik_sag', 0, 0, -.18 * us(173, 177, k) * (1 - us(186, 188, k)) + .35 * son(u, 4, 4)); ek('biyik_sol', 0, 0, -.2 * son(u, 4.6, 4))
    elif 360 <= k < 480:
        h = ss(388, 395, k) * (1 - ss(398, 402, k)); p['hava'] = h; v = ss(403, 412, k) * (1 - ss(438, 446, k)); sp = us(438, 444, k) * (1 - us(458, 465, k)); p['yat'] = 0; ep = (k - 401) / 30
        p['ez'] += -.16 * np.sin(np.pi * cl((k - 401) / 7)) + .10 * h + .05 * sp; p['egx'] += .16 * v; p['egz'] = -.24 * v + .02 * son(ep, 2, 3)      # viraja yatış
        ek('omuz_sol', .2 * v, 0, -(1.25 + .15 * np.sin(k * .22)) * v - .35 * h); ek('omuz_sag', .2 * v, 0, (1.25 + .15 * np.sin(k * .22 + 1)) * v + .35 * h)
        if sp > 0: w = float(sp); kol('sol', (-95, 1010, 40), w, (-1, .2, .3)); kol('sag', (95, 1010, 40), w, (1, .2, .3))
        ek('kalca_sag', .75 * v, 0, 0); ek('bilek_sag', -.35 * v, 0, 0); ek('kalca_sag', -.9 * sp, 0, .55 * sp); ek('bilek_sag', .9 * sp, 0, 0); ek('biyik_sol', 0, -.5 * sp, -.25 * sp); ek('biyik_sag', 0, .5 * sp, .25 * sp)
    elif k >= 690:
        yor = ss(714, 726, k) * (1 - ss(736, 742, k)); p['egx'] += .10 * yor + .10 * ss(738, 744, k) * 0; p['egz'] = .07 * np.sin((k - 700) * .24) * np.exp(-(max(k - 705, 0)) / 14.) * (k >= 700)
        h2 = (ss(748, 754, k) * .45 + ss(753, 761, k) * .55); tut = ss(760, 764, k) * (1 - ss(784, 790, k)); bas = h2 * (1 - ss(784, 792, k)); titre = np.sin(k * 2.7) * (.016 + .028 * ss(762, 781, k)) * tut; p['egx'] += -.26 * h2 * (1 - ss(762, 768, k)) - .05 * tut + titre; p['ez'] += .07 * h2 * (1 - tut) * (1 - ss(784, 790, k)) - .05 * tut + abs(titre) * .8; p['egz'] += titre * .7
        ek('yaprak_sol', -.3 * bas + titre * 3, 0, .10 * tut); ek('yaprak_sag', -.3 * bas - titre * 3, 0, -.10 * tut); ek('biyik_sol', 0, 0, -.30 * bas - titre * 2); ek('biyik_sag', 0, 0, .30 * bas - titre * 2)
        oh = son((k - 786) / 30, 1.1, 2.2); p['egx'] += .13 * oh; p['ez'] -= .06 * oh; ek('yaprak_sol', .35 * oh, 0, .2 * oh); ek('yaprak_sag', .35 * oh, 0, -.2 * oh)
        kol('sol', ara(k, [(758, (-190, 300, 60)), (764, (-70, 418, 262)), (784, (-70, 418, 262)), (792, (-190, 300, 60))]), ss(757, 763, k) * (1 - ss(786, 794, k)), (-1, -.7, .2))
        # tohumu alır, eğilip diker, pışpışlar
        eg = us(808, 822, k) * (1 - us(831, 838, k)); p['egx'] += .42 * eg; p['egz'] += -.34 * eg; p['ez'] -= .10 * eg; p['egy'] = .16 * eg
        vur = -16 * abs(np.sin((k - 822) * np.pi / 4.)) * (822 <= k <= 830); el = ara(k, [(790, (230, 300, 60)), (798, (70, 505, 250)), (803, (190, 430, 250)), (810, (225, 420, 235)), (822, (330, 215, 215)), (831, (330, 230, 215)), (838, (228, 204, -36))]); el = el + np.array([0, vur, 0]); kol('sag', tuple(el), us(790, 797, k) * (1 - us(832, 840, k)), (1, -.3, -.2))
        d = son((k - 838) / 30, 2.4, 3.2); p['egz'] += .05 * d; bk2 = us(840, 848, k); p['egz'] += -.12 * bk2; p['egx'] += .10 * bk2 * (1 - ss(864, 868, k)); sv = us(857, 860, k) * (1 - us(864, 868, k)); p['sevin'] = .55 * sv; p['salla'] = t; p['ez'] += .06 * np.sin((k - 857) * .7) * sv
        u = (k - 870) / 30
        if u > 0: a = np.exp(-4 * u); p['egz'] += .35 * a * ss(0, .06, u); ek('yaprak_sol', 0, 0, .7 * a * np.cos(u * 14) * ss(0, .06, u)); ek('yaprak_sag', 0, 0, .7 * a * np.cos(u * 13) * ss(0, .06, u)); ek('biyik_sag', 0, 0, .6 * a * np.cos(u * 17) * ss(0, .06, u)); ek('biyik_sol', 0, 0, .5 * a * np.cos(u * 16) * ss(0, .06, u))
    return p
def boy_yol(t): x, y, z, ry = yol(t * FPS); return x, y, z, ry
def bebek(k):
    """Topraktan çıkan bebek filiz: ölçek, y, duruş, yüz"""
    g = O['govde']; f = O['filizlen']; y = ara(k, [(f, -1.10), (f + 3, -.70, yav), (g, -.72), (g + 5, .10, yav), (g + 9, 0., hiz)]); u = (k - g - 9) / 30; b = O['biyik']; bo = ara(k, [(b, .02), (b + 3, 1.35, yav), (b + 6, .9), (b + 9, 1.)])
    e = 0.; h1 = ss(859, 863, k) * .5 + ss(863, 868, k) * .7; h1 *= 1 - ss(869, 870.6, k); e += -.4 * h1; v = (k - 870) / 30; pt = ss(-.03, .03, v) * np.exp(-4 * max(v, 0)); e += pt * .75 * np.cos(max(v, 0) * 8)
    kem = dict(yaprak_sol=(-.5 * h1 + pt * 1., 0, .4 * son((k - f - 3) / 30, 4, 4)), yaprak_sag=(-.5 * h1 + pt * 1., 0, -.4 * son((k - f - 3) / 30, 4.4, 4)), biyik_sol=(0, 0, -.5 * h1 - .7 * pt * np.cos(max(v, 0) * 20) - .3 * son((k - b - 3) / 30, 5, 4)), biyik_sag=(0, 0, .5 * h1 + .7 * pt * np.cos(max(v, 0) * 20) + .3 * son((k - b - 3) / 30, 5, 4)))
    yz = yuz(k, [(0, 'kapali'), (851, 'saskin'), (856, 'bak_yukari'), (859, 'ha1'), (863, 'ha2'), (869, 'hapsu'), (883, 'mutlu')]); return dict(y=y, biyik=bo, p=dict(nefes=k / 30, ez=1 - .22 * son(u, 3, 5) + .08 * h1 - .15 * pt, egx=e, kemik=kem, olcek=dict(biyik_sol=bo, biyik_sag=bo)), yuz=yz)
# ---------------- tohum
KONMA = np.array([.004, .396, .148])                             # bıyığın sırtı (boy birimi, y yukarı)
def tohum_ev(k):
    """Açılıştaki ve sondaki karahindiba tohumu: ucunun yeri + eğim (x,z). Dönüş None ise görünmez"""
    if k <= 45: u = max(k / 45., -.5); e = 1 - u; p = KONMA + np.array([-.62 * e ** 1.3 + .10 * np.sin(u * 7.2) * e, .95 * e ** 1.15 + .035 * np.sin(u * 11 + 1) * e, .42 * e + .08 * np.sin(u * 5.4) * e]); return p, (.30 * np.sin(u * 8.1 + .4) * e, .42 * np.sin(u * 6.2) * e + .02), 1.1 * u
    if k < 690: u = (k - 45) / 30; return KONMA, (.10 * son(u, 1.6, 1.8), .16 * son(u, 1.3, 1.6) + .05 * np.sin(k * .11)), 1.1
    u = cl((k - 708) / 30.); e = 1 - u; p = KONMA + np.array([.55 * e ** 1.2 - .09 * np.sin(u * 6) * e, 1.0 * e ** 1.1, .5 * e]); v = (k - 738) / 30; return p, (.28 * np.sin(u * 7) * e + .1 * son(v, 1.6, 1.8), -.36 * np.sin(u * 5.6) * e + .14 * son(v, 1.3, 1.6)), .4 + u
def _d(a, b, c, d=0): return np.array([a, b, c], float)
def sars(k):
    s = np.zeros(3)
    for T, (a, b, g) in HAP.items():
        u = (k - T) / 30
        if 0 <= u < .9 and g: s += g * .030 * np.exp(-6 * u) * np.array([np.sin(u * 58), np.cos(u * 47), .0]) + np.array([0, 0, .34 * g * u * np.exp(-5.5 * u) * 2.2])
    u = (k - 870) / 30
    if 0 <= u < .8: s += .03 * np.exp(-5 * u) * np.array([np.sin(u * 58), np.cos(u * 47), 0]) + np.array([0, 0, .5 * u * np.exp(-5 * u)])
    return s
EL_ = lambda t: np.array([np.sin(t * 1.3) + .5 * np.sin(t * 2.9 + 1), np.sin(t * 1.7 + 2) + .5 * np.sin(t * 3.1), 0]) * .0035
def kamera(k):
    """(konum, hedef, mercek mm, netlik uzaklığı, açıklık yarıçapı) y yukarı, z izleyiciye"""
    A = lambda L: ara(k, L); t = k / FPS
    if k < 120:
        y = us(28, 50, k); s = tohum_ev(k)[0] + np.array([0, .095 - .070 * y, 0]); kp = s + np.array([-.13 - .05 * y, .015 + .05 * (1 - ss(0, 40, k)) + .035 * y, .74 - .30 * y]); kt = s + np.array([.045 * (1 - ss(20, 45, k)), .012 * y, 0]); w = us(60, 100, k)
        p = kp * (1 - w) + _d(.30, .60, 3.08) * w; h = kt * (1 - w) + _d(0, .53, 0) * w; f0 = np.linalg.norm(kp - s); f0 = f0 + .055 * ss(54, 62, k); f = f0 * (1 - w) + 3.2 * w; ap = .026 * (1 - w) + .060 * w; ln = 58 * (1 - w) + 50 * w; p = p + np.array([0, 0, -.24]) * us(100, 120, k)
    elif k < 300:
        p = A([(120, (.30, .60, 2.84)), (146, (-.55, .66, 2.75)), (166, (-.25, .60, 2.45)), (178, (.42, .54, 2.35)), (198, (.62, .56, 2.6)), (222, (0, .56, 3.25)), (240, (0, .53, 3.05))]); h = A([(120, (0, .53, 0)), (146, (-.02, .50, 0)), (178, (.11, .47, 0)), (198, (.10, .47, 0)), (222, (0, .53, 0))]); ln = 50; f = np.linalg.norm(p - h) - .12; ap = .055
    elif k < 480:
        x, y, z, _ = yol(k); iz = float(us(398, 410, k) * (1 - us(436, 452, k))); p = A([(360, (0, 3.05, .012)), (371, (0, 3.0, .02)), (393, (.45, 1.25, 3.45)), (410, (.3, .82, 3.35)), (428, (-.7, .74, 3.35)), (446, (-.25, .92, 3.25)), (466, (0, .60, 2.75)), (480, (0, .58, 2.62))]); h = A([(360, (0, 0, 0)), (371, (0, 0, 0)), (393, (0, .56, 0)), (410, (0, .44, 0)), (428, (0, .42, 0)), (446, (0, .45, 0)), (466, (0, .52, 0)), (480, (0, .54, 0))]); p = p + np.array([x * .72, 0, z * .30]) * iz; h = h + np.array([x * .78, 0, z * .5]) * iz; ln = 50; f = np.linalg.norm(p - np.array([x, .5, z])) - .1 if k > 388 else np.linalg.norm(p - h); ap = .045 * float(ss(372, 398, k)) + .004
    elif k < 600: p = A([(480, (0, .58, 2.62)), (520, (-.30, .30, 3.35)), (565, (.28, .33, 3.25)), (600, (0, .56, 3.05))]); h = A([(480, (0, .54, 0)), (520, (0, .42, 0)), (565, (.02, .44, 0)), (600, (0, .54, 0))]); ln = 50; f = np.linalg.norm(p - h) - .02; ap = .03
    elif k < 690: p = _d(0, .56, 3.05) + np.array([0, 0, -.30]) * ss(604, 688, k); h = _d(0, .54, 0); ln = 50; f = np.linalg.norm(p - h) - .12; ap = .035
    else:
        p = A([(690, (0, .56, 2.75)), (700, (0, .57, 2.95)), (722, (.12, .60, 2.85)), (744, (-.12, .62, 2.35)), (784, (-.06, .62, 2.15)), (806, (.26, .60, 2.6)), (826, (.46, .60, 2.72)), (850, (.54, .60, 2.60)), (870, (.52, .59, 2.50))]); h = A([(690, (0, .54, 0)), (722, (0, .54, 0)), (744, (.0, .52, 0)), (784, (0, .52, 0)), (806, (.08, .49, 0)), (826, (.20, .42, .06)), (850, (.21, .415, .08)), (870, (.21, .415, .08))]); ln = 50; f = np.linalg.norm(p - h) - .14; ap = .05
    s = sars(k); ileri = (h - p) / np.linalg.norm(h - p); return p + EL_(t) + s * [1, 1, 0] - ileri * s[2], h + EL_(t + .3) * .6 + s * [1, 1, 0] * .8, float(ln), float(f + s[2]), float(ap)
BEBEK = dict(x=.47, z=.19, boy=.31)
