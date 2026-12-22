"""Uzun işlemci işini kart kilidi altında ve düşük öncelikle çalıştırır: python src/dusuk.py betik.py [arg]"""
import sys, os, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cek
cek.kilitle()
try: r = subprocess.run([os.path.join(cek.KOK, '.venv', 'Scripts', 'python.exe'), os.path.join(cek.SRC, sys.argv[1]), *sys.argv[2:]], creationflags=0x4000 | 0x08000000, cwd=cek.KOK, stdout=sys.stdout, stderr=sys.stderr, stdin=subprocess.DEVNULL).returncode
finally: cek.birak()
sys.exit(r)
