"""render_shot.py <cekim> <kareler: 0,30,60 | all | a-b> <yuzde> <spp> <cikti koku>"""
import sys, importlib, os, shot as S
name, spec, pct, spp, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), os.path.abspath(sys.argv[5])
mod = importlib.import_module('w_' + name); sh = mod.Shot_((1920, 1080), pct, spp); a, b = S.SHOTS[name]
lo = a - S.PRE if name != 'home' else a; hi = b + (S.POST if name == 'montage' else 0)
if spec == 'all': fr = list(range(lo, hi))
elif '-' in spec[1:] and ',' not in spec: x, y = spec.rsplit('-', 1); fr = [a + i for i in range(int(x), int(y))]
else: fr = [a + int(x) for x in spec.split(',')]
sh.run(fr, f'{out}/{name}', blur=True, skip=spec == 'all' or ('-' in spec[1:] and ',' not in spec) or 'atla' in sys.argv[6:])
