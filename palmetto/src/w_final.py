"""Final: ayni orman, zaman -4 -> 0. Kamera puldan cikar, govde boyunca basa gider ve ilk kareye baglanir (kusursuz dongu)."""
import w_home; from shot import *
class Shot_(w_home.Shot_):
    name = 'final'; dive = .95
    def __init__(s, *a): Shot.__init__(s, *a)
    def setup(s, *a):
        w_home.Shot_.setup(s, *a); ev = s.portal_out; s.portal_out = None; s.portal_in = s.pick(3.35, -.27); i = s.sn.info; f = np.where((i['fl'] > 0) & (i['q0'] < .12) & (i['q0'] > -.60) & (i['s0'] > .45) & (i['s0'] < 7.))[0]; s.src = {int(ev): 'cosmos', int(s.portal_in): 'montage'}; s.win = sorted({int(k) for k in f} | set(s.src))       # ilk dalisin pulu yine kozmosu gosterir
    def fr(s, t): return frames(s.path, s.u0 + .62 * (t - 4), yaw=.10 * np.sin((t - 4) * 1.3 + .5), pitch=key(t - 4, [(-4, .10), (-1.2, .16), (0, .16), (1.4, .24)]))
    def tongue(s, t): return s.flick(t, [2.15, 2.75])
    def cam(s, t):
        q = w_home.Shot_.cam(s, 0.) if t >= 4 else None; fr = s.fr(t)
        sv = key(t, [(0, 3.35), (.9, 3.05), (2.0, 1.45), (2.9, .42), (3.6, .17), (4, .15)]); off = key(t, [(0, (0, -.9, .5)), (.9, (0, -1.12, .72)), (2.0, (.28, -1.42, .62)), (2.9, (.24, -1.10, .24)), (3.5, (.07, -.43, .085)), (3.85, (.024, -.310, .057)), (4, (.02, -.30, .055))])
        P = rel(fr, sv, off, .45); T = at(fr, sv, 0, 0) + np.array([0, 0, key(t, [(0, .02), (2, .05), (3.4, .035), (4, .035)])]); eye = at(fr, EYE_H * HL, -.075, .03); w = float(ss(1.9, 3.0, t)); foc = np.linalg.norm(P - (eye * w + at(fr, sv, -.12, .06) * (1 - w)))
        return P, T, (0, 0, 1), key(t, [(0, 50), (2, 42), (3.2, 56), (4, 62)]), foc, key(t, [(0, 6), (2.4, 4.5), (3.3, 7), (4, 13)])
    def extra_json(s, t):
        if t > 3.4: return {}
        fr = s.fr(t); W = []
        for k in s.win:
            p, n = s.scale_at(fr, k); v = np.array(s.cam_o.matrix_world.translation) - p
            if unit(v) @ n < .12: continue
            o = s.project(s.outline(k, fr)); c = np.mean([q[:2] for q in o], 0)
            if -200 < c[0] < s.res[0] + 200 and -200 < c[1] < s.res[1] + 200 and min(q[2] for q in o) > 0: W.append(dict(k=k, src=s.src.get(k), own=o, nb=[s.project(s.outline(int(j), fr)) for j in s.neighbours(k)]))
        return dict(win=W)
