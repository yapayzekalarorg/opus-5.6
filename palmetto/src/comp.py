"""Birlestirme: pul pencereleri (dalis gecisleri), finaldeki evrenli benekler, parilti, renk, gren -> MP4.
comp.py <kare koku> <cikti.mp4> [--range a b] [--stills klasor k1,k2,...] [--audio wav] [--crf 14]"""
import cv2, numpy as np, json, os, sys, subprocess, argparse
from multiprocessing import Pool
FPS = 30; W0, H0 = 1920, 1080
SHOTS = dict(home=(0, 120), cosmos=(120, 240), voxel=(240, 360), ink=(360, 480), abyss=(480, 600), penrose=(600, 720), montage=(720, 780), final=(780, 900)); ORDER = list(SHOTS)
PRE, OPEN = 20, 24
BLOOM = dict(home=(.80, .16), cosmos=(.62, .55), voxel=(.92, .06), ink=(2, 0), abyss=(.60, .42), penrose=(.93, .08), montage=(.93, .07), final=(.80, .16))
cv2.setNumThreads(2)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def load(root, shot, g):
    p = f'{root}/{shot}/{g - SHOTS[shot][0] + 100:04d}'
    im = cv2.imread(p + '.png', cv2.IMREAD_UNCHANGED)
    if im is None: return None, {}
    im = im[..., :3].astype(np.float32) / (65535. if im.dtype == np.uint16 else 255.); j = {}
    if os.path.exists(p + '.json'): j = json.load(open(p + '.json'))
    return im, j
def poly(shape, pts, k):
    """Kenar yumusatmali cokgen maskesi (alt piksel)."""
    m = np.zeros(shape[:2], np.uint8); q = np.array([p[:2] for p in pts], float) * k; q = np.clip(q, -20000, 20000); cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return m.astype(np.float32) / 255
def cizgi(v):
    """Hareket bulanikligi cekirdegi: v (piksel) boyunca duz cizgi."""
    n = int(np.ceil(max(abs(v[0]), abs(v[1])) / 2)) * 2 + 3; K = np.zeros((n, n), np.float32); c = n / 2 - .5
    for t in np.linspace(-.5, .5, n * 3): x, y = c + v[0] * t, c + v[1] * t; i, j = int(x), int(y); u, w = x - i, y - j; K[j, i] += (1-u)*(1-w); K[j, i+1] += u*(1-w); K[j+1, i] += (1-u)*w; K[j+1, i+1] += u*w
    return K / K.sum()
def hiz(root, g, k):
    """Finaldeki k pulunun (k=None: geri cikis pulu) ekrandaki hizi, 1920 tabaninda piksel/kare; komsu karelerin json'undan."""
    def m(f):
        if not hasattr(hiz, 'c'): hiz.c = {}
        if f not in hiz.c:
            if len(hiz.c) > 6: hiz.c.clear()
            p = f"{root}/final/{f - SHOTS['final'][0] + 100:04d}.json"; J = json.load(open(p)) if os.path.exists(p) else {}; o = lambda q: np.array([v[:2] for v in q['own']], float).mean(0); hiz.c[f] = {q['k']: o(q) for q in J.get('win', [])} | ({None: o(J['in'])} if J.get('in') else {})
        return hiz.c[f].get(k)
    a, b, c = m(g - 1), m(g), m(g + 1); d = [q - p for p, q in ((a, b), (b, c)) if p is not None and q is not None]
    return np.mean(d, 0) if d else np.zeros(2)
def window(A, B, own, nb, grow=1., minopen=(.035, .16), op=None, v=None, tas=0.):
    """A icindeki pulun yerine B evrenini goster. Pul buyudukce B tam kareye oturur."""
    h, w = A.shape[:2]; k = w / W0; q = np.array([p[:2] for p in own], float) * k; x0, y0 = q.min(0); x1, y1 = q.max(0); size = np.sqrt(max((x1 - x0) * (y1 - y0), 1.) / (w * h)); op = float(ss(minopen[0], minopen[1], size)) * grow if op is None else op
    if op <= 0.001: return A
    v = np.zeros(2) if v is None else np.asarray(v) * k * .22; L = float(np.hypot(*v)); v = v * min(1., 90 * k / max(L, 1e-6)); pad = 6 + int(min(L, 90 * k) / 2 + 2); X0, Y0, X1, Y1 = int(max(x0 - pad, 0)), int(max(y0 - pad, 0)), int(min(x1 + pad, w)), int(min(y1 + pad, h))
    if tas > 0: X0, Y0, X1, Y1 = 0, 0, w, h
    if X1 - X0 < 2 or Y1 - Y0 < 2: return A
    m = poly(A.shape, own, k)
    for n in nb: m *= 1 - poly(A.shape, n, k)
    if tas > 0: ds = cv2.distanceTransform((m < .5).astype(np.uint8), cv2.DIST_L2, 5); R_ = 660 * k * tas; m = np.maximum(m, (1 - ss(R_ * .25, R_ * 1.1, ds)).astype(np.float32))      # dalisin son uc karesi: pencere kenarindan disari yumusakca tasar, kosede kalan pul bir karede kaybolmaz
    s = min(1., max((x1 - x0) / w, (y1 - y0) / h) * 1.04); c = (q.min(0) + q.max(0)) / 2; e = float(ss(.45, 1., s)); c = c * (1 - e) + np.array([w / 2, h / 2]) * e
    M = np.array([[s, 0, c[0] - s * w / 2], [0, s, c[1] - s * h / 2]], np.float32); Bs = B if s > .999 else cv2.warpAffine(cv2.GaussianBlur(B, (0, 0), max(.01, .42 / s)) if s < .8 else B, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    sm = m[Y0:Y1, X0:X1]; a = A[Y0:Y1, X0:X1]; b = Bs[Y0:Y1, X0:X1]; full = (1 - float(ss(.75, 1.1, size))) * (1 - min(1., tas * 2.5))
    if full > 0:                                                    # pencere derinligi: kenarda sicak isik + ic golge
        r = max(1.2, .045 * min(x1 - x0, y1 - y0)); bl = cv2.GaussianBlur(sm, (0, 0), r); edge = np.clip(1 - bl, 0, 1) * 2; b = b * (1 - .45 * full * np.clip(edge, 0, 1)[..., None] ** 1.5); th = np.clip((1 - cv2.GaussianBlur(sm, (0, 0), max(.7, r * .30))) * 2, 0, 1)[..., None] ** 2.2
        b = b + np.array([.05, .42, 1.], np.float32) * th * .85 * full                  # BGR turuncu
    yy, xx = np.mgrid[Y0:Y1, X0:X1]; rad = np.hypot((xx - (x0 + x1) / 2) / max(x1 - x0, 1), (yy - (y0 + y1) / 2) / max(y1 - y0, 1)) * 2
    rev = 1 - ss(op * 1.35 - .18, op * 1.35 + .02, rad) if op < 1 else 1.; al = (sm * rev)[..., None]; ring = sm * np.exp(-((rad - op * 1.35 + .08) / .10) ** 2) * (op < .98) * op; P = (b * al + (np.array([.04, .45, 1.], np.float32) * ring[..., None]) * .9).astype(np.float32); al = al.astype(np.float32)
    if L > 1.5: K = cizgi(v); P = cv2.filter2D(P, -1, K, borderType=cv2.BORDER_REPLICATE); al = cv2.filter2D(al, -1, K, borderType=cv2.BORDER_REPLICATE)[..., None]          # govdenin bulanikligindan biraz az: icerideki evren okunsun
    out = a * (1 - al) + P; A = A.copy(); A[Y0:Y1, X0:X1] = out; return A
def bloom(im, th, k):
    if k <= 0: return im
    h, w = im.shape[:2]; f = w / 1920; lin = im ** 2.2; l = lin.max(-1, keepdims=True); br = lin * np.clip((l - th ** 2.2) / (1 - th ** 2.2 + 1e-4), 0, 1); s = cv2.resize(br, (w // 4, h // 4), interpolation=cv2.INTER_AREA); o = 0
    for r, a in ((3, .5), (9, .3), (26, .22), (70, .16)): o = o + cv2.GaussianBlur(s, (0, 0), max(r * f, .6)) * a
    o = cv2.resize(o, (w, h), interpolation=cv2.INTER_LINEAR); return np.clip(lin + o * k * 2.2, 0, 1.4) ** (1 / 2.2)
def paper(w, h):
    r = np.random.default_rng(5); n = sum(cv2.resize(r.normal(0, 1, (int(h / s) + 2, int(w / (s * a)) + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * k for s, a, k in ((1, 1, .35), (2, 6, .55), (3, 1, .5), (40, 1, .5), (160, 1, .6))); return 1 + n[..., None] * .016
def grade(im, shot, g):
    h, w = im.shape[:2]; im = bloom(im, *((.45, .34) if shot == 'montage' and 765 <= g < 773 else (2, 0) if shot == 'montage' and g >= 773 else BLOOM[shot]))
    if shot == 'ink':
        if not hasattr(grade, 'p') or grade.p.shape[:2] != (h, w): grade.p = paper(w, h)
        im = im * grade.p; im = np.clip((im - .02) * 1.05, 0, 1)
    if shot in ('home', 'final'): x = np.clip(im, 0, 1); im = x * (1 - .16) + ss(0, 1, x) * .16; im = im * np.array([.97, 1., 1.025], np.float32)
    if shot == 'cosmos': x = np.clip(im, 0, 1); im = x * .8 + ss(0, 1, x) * .2
    return im
def vign(w, h):
    y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x / w - .5) * 1.25, (y / h - .5) * 1.0) * 1.35; return (1 - .20 * ss(.42, 1.05, r))[..., None].astype(np.float32)
def base(root, shot, g): im, j = load(root, shot, g); return (grade(im, shot, g) if im is not None else None), j
def frame(args):
    root, g = args; shot = next(s for s in ORDER if SHOTS[s][0] <= g < SHOTS[s][1]); A, J = base(root, shot, g); i = ORDER.index(shot); a, b = SHOTS[shot]
    if A is None: return np.zeros((H0 // 2, W0 // 2, 3), np.uint8), g, 'EKSIK'
    note = ''
    if J.get('win'):                                                # final: her benek bir evren
        t = (g - a) / FPS; gr = float(1 - ss(2.0, 3.1, t)); src = ['cosmos', 'voxel', 'ink', 'abyss', 'penrose', 'home', 'voxel', 'cosmos']
        if gr > 0:
            cache = {}
            for q in J['win']:
                sh = q.get('src') or src[(q['k'] * 7 + 3) % len(src)]; f = SHOTS[sh][0] + 18 + ((q['k'] * 13) % 20) + (g - a) % 75
                if sh == 'montage':
                    if g < a + PRE: continue                        # bu pul zaten geri cikis penceresi
                    f = SHOTS[sh][0] + (g - a - PRE) % 60
                if sh not in cache or cache[sh][0] != f: cache[sh] = (f, base(root, sh, f)[0])
                if cache[sh][1] is not None: A = window(A, cache[sh][1], q['own'], q['nb'], gr, minopen=(.006, .022), v=hiz(root, g, q['k']))
    if J.get('out') and i + 1 < len(ORDER) and g >= b - OPEN:           # pencere acilir: once ilk kare donuk, sonra evren oynar
        B, _ = base(root, ORDER[i + 1], max(g, b - PRE))
        if B is not None: A = window(A, B, J['out']['own'], J['out']['nb'], op=float(ss(b - OPEN - 1, b - OPEN + 9, g)), tas={b - 3: .10, b - 2: .24, b - 1: .60}.get(g, 0.))
    if J.get('in') and shot == 'final' and g < a + PRE:
        B, _ = base(root, 'montage', g)
        if B is not None: A = window(A, B, J['in']['own'], J['in']['nb'], op=1., v=hiz(root, g, None) * float(ss(a + 5, a + 12, g)))
    h, w = A.shape[:2]
    if not hasattr(frame, 'v') or frame.v.shape[:2] != (h, w): frame.v = vign(w, h)
    A = A * (1 - (1 - frame.v) * (.4 if shot in ('ink', 'penrose', 'voxel') else 1)); r = np.random.default_rng(g); n = r.normal(0, 1, (h, w, 1)).astype(np.float32); A = A + n * .0065 + (r.random((h, w, 3), np.float32) - .5) / 255
    return (np.clip(A, 0, 1) * 255 + .5).astype(np.uint8), g, note
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('root'); p.add_argument('out'); p.add_argument('--range', nargs=2, type=int, default=[0, 900]); p.add_argument('--stills'); p.add_argument('--audio'); p.add_argument('--crf', default='14'); p.add_argument('--preset', default='slow'); p.add_argument('-j', type=int, default=4); a = p.parse_args(); miss = []
    with Pool(a.j) as pool:
        if a.stills:
            os.makedirs(a.out, exist_ok=True)
            for im, g, n in pool.imap(frame, [(a.root, int(k)) for k in a.stills.split(',')]): cv2.imwrite(f'{a.out}/k{g:04d}.png', im); miss += [g] if n else []
        else:
            ff = None
            for im, g, n in pool.imap(frame, [(a.root, k) for k in range(*a.range)], chunksize=2):
                if n: miss.append(g)
                if ff is None:
                    h, w = im.shape[:2]; cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-'] + (['-i', a.audio] if a.audio else []) + ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', a.preset, '-crf', a.crf, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart'] + (['-c:a', 'aac', '-b:a', '320k', '-t', '30'] if a.audio else []) + [a.out]; ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
                if im.shape[:2] != (h, w): im = cv2.resize(im, (w, h))
                ff.stdin.write(im.tobytes())
            ff.stdin.close(); ff.wait()
    print('eksik kareler:', miss)
