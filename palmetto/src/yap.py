"""Tek giris noktasi: ortam -> bas haritasi -> render (kaldigi yerden) -> muzik -> MP4. Her adim tek basina, sirayla calisir."""
import os, subprocess, sys
S = os.path.dirname(os.path.abspath(__file__)); K = os.path.normpath(os.path.join(S, '..')); PY = os.path.join(K, '.venv', 'Scripts', 'python.exe')
def r(*a): print('>', *a, flush=True); subprocess.run(a, cwd=S, check=True)
os.makedirs(os.path.join(K, 'cache'), exist_ok=True); os.makedirs(os.path.join(K, 'out'), exist_ok=True)
if not os.path.exists(PY): r('uv', 'venv', '--python', '3.12', os.path.join(K, '.venv')); r('uv', 'pip', 'install', '--python', PY, 'numpy', 'scipy', 'opencv-python-headless')
if not os.path.exists(os.path.join(K, 'cache', 'headmap.npz')): r(PY, 'headmap.py')
r(sys.executable, 'render_guvenli.py')
if not os.path.exists(os.path.join(K, 'out', 'muzik.wav')): r(PY, 'audio.py', os.path.join('..', 'out', 'muzik.wav'))
SON, GECICI = (os.path.join(K, 'out', n) for n in ('palmetto.mp4', 'palmetto_yeni.mp4'))
r(PY, 'comp.py', os.path.join('..', 'cache', 'kare'), GECICI, '--audio', os.path.join('..', 'out', 'muzik.wav'), '--crf', '14', '--preset', 'slow', '-j', '2')
os.replace(GECICI, SON); print('HAZIR', SON)          # yarida kesilirse eski video bozulmaz
