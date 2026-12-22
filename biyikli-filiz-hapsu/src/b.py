"""Deneme koşusu: kart kilidi + bellek denetimi + düşük öncelikli tek Blender. python src/b.py betik.py [argümanlar]"""
import os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cek
BL = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
if __name__ == '__main__':
    cek.al(); vm = tm = 0; rm = 99; T = time.time()
    try:
        p = subprocess.Popen([BL, '-b', '--factory-startup', '-P', os.path.join(cek.SRC, sys.argv[1]), '--', *sys.argv[2:]], stdout=open(os.path.join(cek.CACHE, 'blender.txt'), 'w'), stderr=subprocess.STDOUT, creationflags=0x4000 | 0x08000000)
        while p.poll() is None:
            time.sleep(1.5); v, t = cek.gpu(); vm, tm, rm = max(vm, v), max(tm, t), min(rm, cek.ram())
            if rm < .35 or v > 5000: print('BELLEK SINIRI', rm, v); p.kill(); p.wait()
    finally: cek.birak()
    s = open(os.path.join(cek.CACHE, 'blender.txt'), encoding='utf8', errors='replace').read()
    print('\n'.join(l for l in s.split('\n') if any(k in l for k in ('SURE', 'Error', 'error', 'File "', '>>')) and 'HIP' not in l)[:4000])
    print(f'{time.time()-T:.0f}s VRAM {vm:.0f} MB, {tm:.0f} C, en az RAM {rm:.2f}, cikis {p.returncode}')
