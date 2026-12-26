"""Bas plakalari: elle cizilmis duzlemsel cizge -> dikis mesafesi, plaka kimligi ve renk haritasi.
h: burundan enseye (0..1.1), q: tepeden cene altina (0..1). Calistir: .venv python src/headmap.py"""
import numpy as np, sys, os
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shape import *
NH, NQ, HM = 1500, 1100, 1.12
P = dict(
 R1=(.026,0), R2=(.036,.19), R3=(.022,.47),
 I0=(.115,0), I1=(.118,.17), I2=(.105,.225),
 N0=(.030,.40), N1=(.170,.395), N2=(.165,.265),
 F0=(.262,0), F1=(.275,.125), P2=(.285,.215), P1=(.185,.245),
 F2=(.425,.115), F3=(.525,0),
 S2=(.33,.235), S3=(.475,.225), S4=(.49,.20),
 L1=(.255,.405), L2=(.262,.29), O1=(.338,.285), O2=(.338,.405),
 A1=(.565,.25), A2=(.70,.235), A3=(.80,.11), A0=(.785,0),
 B1=(.455,.285), B2=(.545,.31), B3=(.555,.385), B4=(.452,.412), B5=(.548,.452), B6=(.463,.355),
 T1=(.67,.33), T2=(.665,.40), T3=(.655,.455), T4=(.78,.30), T5=(.79,.385), T6=(.79,.47),
 U1=(.080,.430), U2=(.150,.415), U3=(.232,.425), U4=(.318,.452), U5=(.392,.474), U6=(.482,.462), U7=(.578,.448), U8=(.690,.462), U9=(.80,.50),
 M0=(.022,.60), M1=(.098,.572), M2=(.172,.565), M3=(.258,.565), M4=(.348,.572), M5=(.425,.580), M6=(.515,.587), M7=(.61,.587), M8=(.715,.574), M9=(.81,.555),
 m1=(.075,.578), m2=(.135,.568), m3=(.20,.564), m4=(.28,.567), m5=(.365,.574), m6=(.445,.582), m7=(.53,.588), m8=(.635,.585), m9=(.75,.568), J1=(.05,.74), J2=(.105,.72), J3=(.17,.705), J4=(.24,.70), J5=(.32,.70), J6=(.40,.70), J7=(.49,.70), J8=(.59,.695), J9=(.70,.68), J10=(.80,.655),
 C0=(.05,.88), C1=(.10,1.0), C2=(.12,.83), C3=(.34,.82), C4=(.36,1.0), C5=(.56,.84), C6=(.58,1.0), K0=(.035,1.0),
)
LINES = """R1 R2 N0 R3 M0|R2 I2|I0 I1 I2 N2|I2 P1|N2 P1|P1 P2|P1 L2|N2 N1|N0 U1|U1 U2 N1|N1 L1|U2 U3|L2 L1|L2 O1|P2 S2|P2 F1|F0 F1 F2 F3|F1 S2|P2 S2
|F2 S4|S4 S3|S4 A1|S3 B1|A1 A2 A3 A0|A1 B2|B1 B2|B2 B3|B6 B3|B3 B5|B4 B5|B5 U7|A2 T1|B3 T2|T1 T2 T3|T3 U8|A2 T4|T2 T5|T3 T6|T4 T5 T6 U9
|L1 U3|U3 U4 U5 U6 U7 U8 U9|O2 U4|L1 O2|R3 U1|U1 M1|U2 M2|U3 M3|U4 M4|U5 M5|U6 M6|U7 M7|U8 M8|U9 M9
|m1 J1|m2 J2|m3 J3|m4 J4|m5 J5|m6 J6|m7 J7|m8 J8|m9 J9|M9 J10|J1 J2 J3 J4 J5 J6 J7 J8 J9 J10|J1 C0 K0|C0 C2|C2 J3|C2 C3 C5|C3 C4|C5 C6|C3 J6|C5 J8|C0 C1|C5 J9"""
MOUTH = "M0 M1 M2 M3 M4 M5 M6 M7 M8 M9"
MID = [("R1","I0"),("I0","F0"),("F3","A0"),("C1","C4"),("C4","C6")]

h = np.linspace(0, HM, NH); q = np.linspace(0, 1, NQ); H, Q = np.meshgrid(h, q, indexing='ij')
Pm = perim(h * HL); X = H * HL; Y = Q * Pm[:, None]
def curve(names, n=14):
    """Noktalardan yumusak (Catmull-Rom) cizgi; plakalar koseli cokgen gibi durmasin."""
    p = np.array([P[a] for a in names.split()], float)
    if len(p) == 2:
        a, b = p; t = np.linspace(0, 1, 8)[:, None]; return a + (b - a) * t
    e = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(e) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(.5 * (2*e[i] + (e[i+1]-e[i-1])*t + (2*e[i-1]-5*e[i]+4*e[i+1]-e[i+2])*t**2 + (3*e[i]-e[i-1]-3*e[i+1]+e[i+2])*t**3))
    return np.vstack(out + [p[-1:]])
def dist(polys):
    D = np.full(H.shape, 9., np.float32)
    for c in polys:
        x = c[:, 0] * HL; y = c[:, 1] * perim(x)
        for k in range(len(c) - 1):
            a, b = np.array([x[k], y[k]]), np.array([x[k+1], y[k+1]]); m = .03
            i0, i1 = np.searchsorted(h * HL, [min(a[0], b[0]) - m, max(a[0], b[0]) + m]); sl = slice(max(i0,0), min(i1+1, NH))
            d = b - a; t = np.clip(((X[sl]-a[0])*d[0] + (Y[sl]-a[1])*d[1]) / max(d @ d, 1e-12), 0, 1)
            D[sl] = np.minimum(D[sl], np.hypot(X[sl]-a[0]-t*d[0], Y[sl]-a[1]-t*d[1]))
    return D
seams = [curve(s) for s in LINES.replace('\n', '').split('|') if s.strip()]
seams += [np.array([P[a], P[b]], float) for a, b in MID]
mouth = [curve(MOUTH)]
eye = np.hypot(X - EYE_H * HL, Y - EYE_Q * perim(EYE_H * HL)) - EYE_R
D = np.minimum(dist(seams), np.abs(eye)); DM = dist(mouth)
Da = np.minimum(D, DM)
ids, n = ndi.label(Da > .0011)
idx = ndi.distance_transform_edt(ids == 0, return_distances=False, return_indices=True); ids = ids[tuple(idx)]
print('plaka sayisi', n)

rng = np.random.default_rng(11)
def fbm(shape, base, oct=5, seed=0):
    r = np.random.default_rng(seed); o = np.zeros(shape); a = 1; t = 0
    for k in range(oct):
        g = r.random((base[0]*2**k + 3, base[1]*2**k + 3))
        o += a * ndi.map_coordinates(g, np.meshgrid(np.linspace(0, base[0]*2**k, shape[0]), np.linspace(0, base[1]*2**k, shape[1]), indexing='ij'), order=3); t += a; a *= .5
    return o / t
# --- renk: iki yani farkli (simetrik degil), gercek Palmetto'daki gibi plaka plaka leke
col = np.zeros((NH, 2 * NQ, 3), np.float32)
base = np.array([.80, .735, .74]); snout = np.array([.80, .64, .585])
OR, RU, GB, DK = np.array([.74,.075,.006]), np.array([.36,.035,.010]), np.array([.25,.19,.165]), np.array([.075,.035,.025])
def pid(hh, qq): return ids[int(hh/HM*(NH-1)), int(qq*(NQ-1))]
PL = dict(internasal=pid(.08,.10), prefrontal=pid(.2,.1), frontal=pid(.36,.05), parietal=pid(.62,.1), supraoc=pid(.40,.19), temporal=pid(.61,.33), temp2=pid(.72,.28), nasal=pid(.10,.28), lab6=pid(.52,.53), loreal=pid(.21,.34))
for side in (0, 1):
    c = np.broadcast_to(base, (NH, NQ, 3)).copy()
    k = ss(.26, .02, H)[..., None]; c = c * (1 - k) + snout * k
    tone = rng.uniform(.95, 1.03, n + 2)[ids][..., None]; c = c * tone
    n1, n2, n3 = (fbm((NH, NQ), (10, 9), 6, 20 + side * 10 + j) for j in range(3))
    k = (.10 * ss(.42, .62, n1))[..., None]; c = c * (1 - k) + np.array([.70, .52, .56]) * k
    def spot(pl, amt, colr, nn, soft=.05, grad=0.):
        global_mask = (ids == PL[pl]) * ss(-.0002, .0022, D)
        m = global_mask * ss(1 - amt - soft, 1 - amt + soft, nn + grad)
        return m[..., None]
    todo = ([('internasal', .62, GB, n1), ('internasal', .52, RU, n2), ('prefrontal', .47, OR, n3), ('frontal', .50, GB, n1), ('frontal', .455, OR, n2), ('parietal', .40, OR, n3), ('temporal', .40, OR, n1)] if side == 0 else
            [('internasal', .42, OR, n1), ('prefrontal', .56, GB, n1), ('prefrontal', .44, RU, n2), ('frontal', .50, GB, n1), ('frontal', .455, OR, n2), ('parietal', .43, GB, n1), ('parietal', .39, OR, n2), ('temp2', .46, OR, n3)])
    if side == 1:   # alin plakasi ortada tek parca: iki yaninin lekeleri ortada bulussun
        n1b, n2b = keep
        f = ss(.03, .10, Q); n1f, n2f = n1b * (1 - f) + n1 * f, n2b * (1 - f) + n2 * f
        todo = [(a, b, cc, (n1f if (a == 'frontal' and nn is n1) else n2f if (a == 'frontal' and nn is n2) else nn)) for a, b, cc, nn in todo]
    keep = (n1, n2)
    for pl, amt, colr, nn in todo:
        m = spot(pl, amt, colr, nn); c = c * (1 - m) + colr * m
    seam = np.exp(-(Da / .0010) ** 2)[..., None]; c = c * (1 - .40 * seam) + np.array([.40, .27, .27]) * .40 * seam
    c *= (1 - .55 * np.exp(-(DM / .0022) ** 2))[..., None]
    dn = np.hypot(X - NOS_H * HL, Y - NOS_Q * perim(NOS_H * HL))
    k = np.exp(-(dn / .0085) ** 4)[..., None]; c = c * (1 - k) + np.array([.42, .17, .14]) * k
    k = np.exp(-(dn / .0042) ** 4)[..., None]; c = c * (1 - k) + np.array([.03, .012, .012]) * k
    k = np.exp(-(eye / .0028) ** 2)[..., None]; c = c * (1 - .7*k) + np.array([.30, .22, .23]) * .7*k
    if side == 0: col[:, NQ:] = c            # q>0
    else: col[:, :NQ] = c[:, ::-1]           # q<0
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cache', 'headmap.npz')
rear = np.clip(ndi.gaussian_filter((ids == ids[int(1.0/HM*(NH-1)), 300]).astype(np.float32), 4), 0, 1)
np.savez(out, REAR=rear, D=D.astype(np.float32), DM=DM, col=np.clip(col, 0, 1), HM=HM, ids=ids.astype(np.int16))
import cv2
cv2.imwrite(os.path.relpath(out.replace('.npz', '.png')), (np.clip(col, 0, 1) ** (1/2.2) * 255).astype(np.uint8)[..., ::-1])
