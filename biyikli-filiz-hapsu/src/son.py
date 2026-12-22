"""Tek giriş noktası: eksik dokular -> son render -> ses -> birleştirme -> ölçüm. Yarıda kalırsa aynı komut sürdürür: python src/son.py"""
import os, subprocess, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cek
PY = os.path.join(cek.KOK, '.venv', 'Scripts', 'python.exe'); S = cek.SRC; os.chdir(cek.KOK); LG = open('cache/son.log', 'a', encoding='utf8')
def kos(ad, *a, py=PY):
    cek.yaz('>>', ad); r = subprocess.run([py, *a], stdout=LG, stderr=subprocess.STDOUT, creationflags=0x4000 | 0x08000000, cwd=cek.KOK, env=dict(os.environ, PYTHONIOENCODING='utf-8')).returncode; cek.yaz('<<', ad, 'cikis', r)
    if r: sys.exit(r)
eks = [k for k in range(246, 361) if not os.path.exists(f'cache/perde/{k:04d}.png')]
if eks: kos('perde', os.path.join(S, 'dusuk.py'), 'perde2d.py', f'{eks[0]}-{eks[-1]}')
if not all(os.path.exists(f'cache/ebru/y_{k:04d}.jpg') for k in range(361, 505)): kos('ebru', os.path.join(S, 'dusuk.py'), 'ebru2d.py')
kos('render', os.path.join(S, 'render.py'), '--hedef', 'cache/kare', py=sys.executable)
kos('ses', os.path.join(S, 'ses.py'))
kos('kuru', os.path.join(S, 'kuru.py')); time.sleep(20); kos('birlestir', os.path.join(S, 'dusuk.py'), 'birlestir.py', '--kaynak', 'cache/kare', '--cikti', 'out/filiz_evrenler.mp4')
kos('olc', os.path.join(S, 'olc.py')); cek.yaz('SON_HEPSI_TAMAM')
